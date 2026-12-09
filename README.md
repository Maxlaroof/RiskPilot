# RiskPilot — Portfolio Analytics & Cloud LLM

[![Tests and deployment](https://github.com/Maxlaroof/RiskPilot/actions/workflows/tests.yml/badge.svg)](https://github.com/Maxlaroof/RiskPilot/actions/workflows/tests.yml)

Analyze stock, ETF and cryptocurrency portfolios with Python and Streamlit.
Explore historical performance, VaR/ES, backtesting and stress scenarios,
then generate an AI explanation with Ollama hosted on Azure Container Apps.

[Live demo](https://riskpilot-app.bravewave-db582682.germanywestcentral.azurecontainerapps.io/) ·
[Run locally](#run-locally) · [Run tests](#run-tests) ·
[Financial assumptions](#financial-assumptions-and-limitations)

## Current capabilities

- **Portfolio builder:** name/ticker search for stocks, ETFs and crypto;
  controlled add/remove, editable weights and duplicate rejection.
- **Risk analytics:** historical/parametric/Monte Carlo VaR, historical ES,
  drawdown, concentration, correlations, rolling backtesting and stress tests.
- **Explicit calendars:** 365 consecutive daily observations for crypto-only
  portfolios; 252 shared-price observations for stock/ETF/mixed portfolios.
  Align prices before calculating returns to preserve weekend crypto moves.
- **Real cloud inference:** qwen2.5:3b runs independently of the Mac; an HTTPS
  gateway authenticates the website and blocks model administration routes.
- **Dashboard and exports:** four themed tabs, performance cards/charts,
  factual summary, AI commentary and downloadable JSON/TXT reports.
- **Engineering:** Docker, Bicep, GitHub Actions CI/CD and Azure OIDC deployment;
  **210 automated tests** passed at the current verified checkpoint.

Verified code checkpoint: `62f1bd2b5a2533cdf1b87b09c9b7f040e08897e3`;
[tests and deployment succeeded](https://github.com/Maxlaroof/RiskPilot/actions/runs/48396997381).
The user confirmed crypto support and then duplicate prevention on Azure.
`v2.0.0` freezes the earlier V2 release; current `main` includes the subsequent
crypto and duplicate-fix extensions. The implementation record below preserves
historical checkpoints and their limitations.

This is a noncommercial engineering prototype. Historical estimates are not
forecasts; financial meaning of AI text still requires review. Prices must use
a common quotation currency, since currency conversion is not implemented.
Portfolio accounts/wallet synchronization, derivative/bond pricing and fees are
outside the implemented scope. The student-credit demo may be unavailable or
slow to start; no general availability or latency target has been established.

### CV description — French

> **RiskPilot — Python, Streamlit, Ollama, Docker, Azure, GitHub Actions.**
> Développement d’une application d’analyse de portefeuilles actions, ETF et
> cryptomonnaies : performance, VaR/ES, backtesting, scénarios de stress et
> rapports exportables. Intégration d’un LLM hébergé sur Azure, déploiement
> automatisé par CI/CD et 210 tests automatisés.

Use a public repository link on a CV only after its visibility has actually
been changed and anonymous access verified. This checkpoint does not change
repository visibility or add a project license. Third-party data and model
terms remain separate; the packaged Qwen model carries the Qwen Research
license documented below.

## Overview

RiskPilot explores the full engineering workflow behind a financial
analytics application: market data retrieval, portfolio calculations,
automated testing, containerization and cloud deployment.

RiskPilot provides quantitative analytics and real Ollama (qwen2.5:3b)
inference from the Azure website, independently of the developer's Mac.
The site calls a CPU inference service over HTTPS with a server-side secret.
Python generates the factual summary; named LLM metrics and reported numbers
are checked before the commentary is displayed. These checks do not provide
exhaustive validation of its financial meaning.

## Version 2 — verified prototype scope

The three requested V2 features were accepted on **2026-12-09**:

| Feature | Observed result |
| --- | --- |
| Real cloud LLM | Full AI paragraphs generated from the Azure site without the Mac; HTTPS gateway requires a server-side key. |
| Portfolio instrument selection | Name/ticker search for stocks and ETFs; adding and removing holdings confirmed on Azure, with weights preserved. |
| Dashboard design | Navy/teal theme, four tabs, sidebar settings, metric cards and allocation/performance/risk charts; user approved the deployed design. |

Verification baseline: application commit
`54b9bd49af2a046223ac1b6d711d44dfbfd385ea`, **192 local automated tests passed**,
and [CI/deployment run 48386929102](https://github.com/Maxlaroof/RiskPilot/actions/runs/48386929102)
succeeded. On 2026-12-09, the site and gateway health checks returned HTTP 200;
model listing without a key returned 401 and the administration path returned
404. These checks do not prove general availability or comprehensive security.

Final user walkthrough: the redesigned site generated another AI summary and
both JSON/TXT downloads were opened. The downloaded JSON parsed successfully;
its content exactly matched the JSON embedded in the TXT, and the complete TXT
matched `build_analysis_prompt(report)`. This sample contains **501 returns**,
2024-12-10 to 2026-12-09, default weights and 95% confidence. Displayed AI values
match its rounded metrics: cumulative return **22.79%**, annualized return
**10.88%**, volatility **14.27%**, drawdown **-12.90%**, historical/parametric/Monte
Carlo VaR **1.32% / 1.43% / 1.45%**, and historical ES **2.02%**. The paragraph
distinguishes the VaR threshold from the ES tail mean; this is one accepted
example, not a financial-quality certification. The downloads remain local;
the older examples below document V1 and are intentionally retained.

### V2 walkthrough

1. **Overview**: inspect performance cards, history dates and charts; adjust
   price history/confidence in the sidebar.
2. **Portfolio**: search a stock/ETF and verify its exchange; add it at 0%,
   edit weights to total 100%, then remove it as needed.
3. **Risk & scenarios**: view daily VaR/ES, expand correlations/backtesting,
   and enter hypothetical shocks in the stress table.
4. **Reports & AI**: compare the factual summary with a generated AI paragraph
   and download the JSON report and TXT analysis request.

The requested V2 prototype scope is complete. The annotated `v2.0.0` tag was
published and verified on commit `f44328894033afa00b5a43abb31c758e07a6ce24`;
[its CI/deployment succeeded](https://github.com/Maxlaroof/RiskPilot/actions/runs/48390527745).
V1 remains frozen at `v1.0.0`. Current `main` contains the later crypto and
UI corrections described in the implementation record.

Remaining limitations: historical-data/provider dependence; no currency
conversion, transaction costs or derivative/bond pricing; no persistent
portfolio accounts; no measured latency/reliability benchmark or exhaustive
AI semantic validation. The gateway protects the backend but the public site
has no per-user inference quota. Availability still depends on student credits;
current balance and expiration were not rechecked for this closure. The model's
Qwen Research license limits this prototype to its permitted noncommercial use.

## Version 1 — presentable prototype

Version 1 freezes the existing analytics, exports and deployment workflow.
The local AI is an optional experimental writing aid; it remains disabled
on the public Azure demo. It is not part of the financial validation claim.
Future corrections and features will be scoped separately on request.

### Verification baseline

- Code commit: `3c4c4d39d7b87f2de5e9b9c57d969855d977609a`.
- [GitHub Actions run 46509332331](https://github.com/Maxlaroof/RiskPilot/actions/runs/46509332331): tests and deployment succeeded.
- Final local check on 2026-11-30: **148 tests passed** in a preparation copy
  of that code; no live LLM or market-data service is exercised by this suite.
- Azure Streamlit health endpoint returned `ok`, **HTTP 200**, on 2026-11-30.
- Manual dashboard, exports and clean infrastructure recreation checks are
  recorded below. A health check alone does not validate all calculations.
- The release tag `v1.0.0` records the V1 presentation commit `b4c07ee`;
  the implementation record below describes subsequent V2 work.

### Presentation material

- [Recorded JSON report](examples/performance-report-2026-11-30.json): an
  unchanged user download, with 499 return observations from 2024-12-03 to
  2026-11-30, default weights and 95% confidence.
- [Matching TXT analysis request](examples/analysis-request-2026-11-30.txt):
  generated from that recorded JSON using the application's existing function;
  its embedded JSON was checked for equality with the example report.
- [Concentration screenshot](docs/demo/concentration.png): HHI 0.285 and
  effective holdings 3.51 for the default allocation.
- [Stress-test screenshot](docs/demo/stress-test.png): the demonstration's
  hypothetical shocks produce -6.50%.
- [Allocation-validation screenshot](docs/demo/allocation-validation.png):
  a 99% allocation is rejected.

These three screenshots were supplied during the earlier 2026-11-30 manual
walkthrough, before the final code checkpoint; they are evidence of those
checks, not captures certified against the release image. The report is a
dated example, not a market-data fixture expected to match future live runs.

![Default portfolio concentration](docs/demo/concentration.png)

![Hypothetical portfolio stress test](docs/demo/stress-test.png)

### Short presentation (French)

> RiskPilot est une application Python qui permet d'analyser la performance
> et les risques d'un portefeuille. Elle calcule les rendements, la volatilité,
> le drawdown, la VaR et l'Expected Shortfall, avec backtesting, scénarios de
> stress et rapports téléchargeables. L'application utilise Streamlit et Docker,
> et GitHub Actions automatise ses tests et son déploiement sur Azure avec OIDC.
> Une IA locale peut reformuler le rapport ; cette fonction reste expérimentale,
> car les contrôles numériques ne garantissent pas la justesse des explications.

Use the existing demonstration checklist below for the live walkthrough.
The principal limitations remain historical/distribution assumptions,
external market-data dependence, and incomplete semantic validation of AI
commentary. This release is a demonstrable engineering prototype, not a
production-validated financial model.

## Live demo

https://riskpilot-app.bravewave-db582682.germanywestcentral.azurecontainerapps.io/

The first request may take longer while the application starts.
Demo availability depends on the project's student cloud credits.

## Demonstration checklist

Use the Azure demo for the analytics walkthrough (about five minutes):

1. Keep SPY 40%, QQQ 25%, IEF 20% and GLD 15%; select **2 years** and
   **95%** confidence. Confirm that the allocation totals 100%.
2. Show **Portfolio Concentration**: HHI is 0.285 and effective holdings
   rounds to 3.51. These depend on weights only. In **Asset Return
   Correlations**, explain that historical co-movement differs from allocation
   concentration; correlations depend on the selected observations.
3. Show performance, drawdown and one-session risk estimates. Explain that
   VaR is a loss threshold, not a maximum guaranteed loss. Historical ES is
   the mean loss in the adverse tail defined by historical VaR.
4. Open **Historical VaR Backtesting**. Each estimate uses the previous
   252 returns. Explain exceptions and the Kupiec coverage result without
   presenting a non-rejection as proof that the risk model is correct.
5. In **Portfolio Stress Testing**, enter shocks of -10%, -10%, 0% and 0%
   for SPY, QQQ, IEF and GLD respectively. The weighted portfolio impact
   should be -6.50%. This is a hypothetical scenario, not a forecast.
6. Compare **Factual Portfolio Summary** with the displayed metrics; download
   the JSON report and TXT analysis request. Open both files and check the
   portfolio weights and reported confidence level. The JSON does not export
   the full dashboard (for example, correlations and stress results).
7. Optionally change SPY to 39%: the 99% allocation should stop analytics
   with a validation message. Restore 40% afterwards.

Market data and the rolling date range change over time; historical returns,
VaR and correlations are not fixed acceptance values. Record the date range
and deployed commit when capturing demo results. This walkthrough reproduces
inputs and checks, not an immutable market-data snapshot.

For a separate local AI demonstration, follow **Experimental local AI** below.
Compare any generated draft with the factual summary and review its meaning;
passing numerical checks does not certify the commentary. AI stays disabled
on Azure. Access to Azure console logs was confirmed through both the portal
and Cloud Shell on 2026-11-30; only startup output was observed, so this does
not demonstrate a custom failure event emitted in Azure. The three failure
paths are covered by mocked application tests.

### Recorded Azure checks — 2026-11-30

The user verified the following on the public Azure application:

- Default weights: SPY 40%, QQQ 25%, IEF 20%, GLD 15%; two-year history
  and 95% confidence. Concentration and correlation displays had also been
  checked in the earlier walkthrough.
- Shocks of -10%, -10%, 0%, 0% produced a portfolio return of **-6.50%**.
- JSON and TXT downloads worked. The JSON embedded in the TXT matched the
  separately downloaded JSON, including weights and confidence level.
- The exported sample contained **499 daily returns**, from **2024-12-03**
  through **2026-11-30**. This is a dated observation, not a fixed fixture.
- Reducing SPY to 39% produced a 99% allocation and the expected validation
  message, stopping the analytics workflow. Restore SPY to 40% for the demo.

Repository checkpoint: `aefb56b` (documentation); the exact running image SHA
was not captured with these manual checks. These observations complement
unit tests and CI health checks; they are not a full financial model audit
or a fresh qualitative review of the local AI. The prototype supports a
technical demonstration; systematic AI evaluation remains an open work item.

## Features

- Interactive portfolio editor with ticker and allocation validation.
- Stock/ETF search by name or ticker, explicit add/remove controls and preserved allocations.
- Historical adjusted prices retrieved through yfinance.
- Cached market data retrieval.
- Configurable price history and risk confidence level.
- Weighted daily portfolio returns.
- Portfolio weight concentration (HHI) and effective number of holdings.
- Historical Pearson correlation matrix on shared daily returns; constant-series correlations remain undefined.
- Historical Value at Risk (VaR).
- Parametric VaR under a normal-distribution assumption.
- Historical Expected Shortfall (ES).
- Monte Carlo VaR using simulated asset returns.
- Cumulative return and annualized performance indicators.
- Drawdown chart and maximum drawdown.
- Rolling historical VaR backtesting and Kupiec coverage test.
- Hypothetical stress scenarios with per-asset contributions.
- Structured JSON report and downloadable analysis prompt.
- Factual summary generated using fixed definitions.
- Optional AI commentary with structured metric validation, using local Ollama or the protected Azure inference service.

## Architecture

Market data → Python analytics modules → Streamlit dashboard

GitHub Actions → Bicep compilation → Automated tests → Docker build
→ Container import and startup checks → GitHub Container Registry
→ Azure OIDC login → Container image update → Health check

Bicep defines the environment, application, GitHub identity, federation and
application-scoped role. Initial provisioning uses an authorized Azure account;
subsequent image deployments run automatically for eligible pushes to `main`.

## Project structure

- `app.py`: Streamlit interface and analysis workflow.
- `market_data.py`: price retrieval and data checks.
- `portfolio.py`: weighted portfolio returns.
- `risk.py`: VaR and Expected Shortfall calculations.
- `performance.py`: performance and drawdown calculations.
- `tests/`: automated tests.
- `Dockerfile`: application container definition.
- `.github/workflows/tests.yml`: compilation, tests, image publication and Azure deployment.
- `.github/workflows/azure-auth.yml`: manually triggered OIDC access check.
- `infra/main.bicep`: Container Apps environment and application.
- `infra/github-identity.bicep`: GitHub identity, OIDC federation and application role.

## Run locally

Use Python 3.12.

From the project directory:

    python -m pip install -r requirements.txt
    python -m streamlit run app.py

## Run tests

    python -m pip install -r requirements-dev.txt
    python -m pytest -v

The automated suite covers financial calculations,
market-data checks, backtesting, stress scenarios, reporting,
the Ollama client, structured metric validation and Streamlit integration.
LLM calls are mocked in automated tests; live output quality requires
separate evaluation.

Passing these tests does not constitute complete financial model validation.

## Run with Docker

Build the image:

    docker build -t riskpilot:local .

Start the application:

    docker run --rm --name riskpilot -p 127.0.0.1:8502:8501 riskpilot:local

Open http://localhost:8502 in your browser.

## Continuous integration

The GitHub Actions workflow:

1. Compiles both Bicep templates.
2. Installs dependencies and checks their compatibility.
3. Runs the automated tests.
4. Builds the Docker image and checks application module imports inside it.
5. Checks the container's Streamlit health endpoint.
6. Publishes SHA-tagged and `latest` images to GHCR on successful pushes to `main`.
7. Uses Azure OIDC to deploy the tested SHA-tagged image after publication.
8. Checks Azure provisioning and the deployed Streamlit health endpoint.

Pull requests and manual runs perform checks without publishing or deploying.
Older commits are skipped if a newer commit is already present on `main` when
the deployment step starts. Deployments are serialized.

Published images use `ghcr.io/maxlaroof/riskpilot:<full-commit-sha>`.
Azure deployments use the SHA tag rather than `latest`.
The health checks verify server startup; they do not independently validate
every dashboard calculation. Automated application tests use mocked market data
and LLM responses.

## Financial assumptions and limitations

- Portfolio weights are long-only and total 100%.
- Weight concentration uses HHI = sum of squared decimal allocation weights;
  effective holdings = 1 / HHI. These measures do not account for correlations
  or overlapping fund holdings ([MSCI IndexMetrics](https://www.msci.com/documents/10199/402635a5-fd5d-498e-985a-1bec8ff8d8b1)).
- Returns assume rebalancing to the selected weights at each shared observation date.
- Transaction costs, taxes and slippage are excluded.
- Annualization uses the explicitly selected calendar: 252 shared observations
  for stocks/ETFs/mixed portfolios, or 365 consecutive daily observations for crypto-only portfolios.
- Risk estimates use one calendar day in crypto-only mode, or one shared-price
  observation interval of variable duration in stock/ETF/mixed mode. They are
  not interchangeable one-calendar-day estimates.
- Parametric and Monte Carlo estimates rely on distribution assumptions.
- Historical estimates depend on the selected sample and may miss future extremes.
- Market data availability and quality depend on the external provider.
- Currency conversion and multi-currency portfolio accounting are not implemented.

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

### Runtime diagnostics

Streamlit records failures through the named Python logger `riskpilot.app`:

| Event | Level | Meaning |
| --- | --- | --- |
| `market_data_load_failed` | ERROR | Market price loading failed. |
| `local_ai_generation_failed` | ERROR | Local generation failed technically. |
| `local_ai_draft_rejected` | WARNING | An AI draft failed validation. |

These RiskPilot event records contain only the event name and exception type.
They omit exception messages, tracebacks, portfolio data, prompts and AI replies.
The logger reuses Python logging without adding handlers on Streamlit reruns.

Inspect local container output with `docker logs riskpilot`. On Azure, open the
dashboard to start a replica if it has scaled to zero, then inspect the
[console log stream](https://learn.microsoft.com/en-us/azure/container-apps/log-streaming):

```bash
az containerapp logs show \
  --name riskpilot-app \
  --resource-group rg-riskpilot-dev \
  --type console \
  --tail 20
```

This adds application diagnostics; persistent log storage remains disabled.

### Provision or reapply the Bicep templates

Both templates have been applied to the existing Azure resources. OIDC login,
image deployment and the health check passed afterwards.

On 2026-11-30, both templates were also deployed into a clean temporary resource
group in `polandcentral`. The environment, application, managed identity, OIDC
federation and application-scoped role were created successfully. The recreated
application returned `ok` with HTTP 200; its factual summary and JSON download
were checked manually. The temporary group was then deleted and `az group exists`
returned `false`.

This test validated fresh resource provisioning and application startup. The
new identity was not connected to GitHub Actions during this test; the existing
installation's OIDC deployment flow was validated separately.

Region selection must satisfy both subscription policy and available quota.
During this test, `germanywestcentral` had reached its environment quota and
`francecentral` was disallowed by subscription policy; `polandcentral` passed.
Check the subscription's allowed-region policy before choosing another region.

Prerequisites:

- A target resource group and an Azure account authorized to provision the
  resources and create role assignments. The GitHub deployment identity has
  permissions only on the application and cannot bootstrap this infrastructure.
- An image already published by a successful `RiskPilot Tests` run, identified
  by its full commit SHA.
- Azure CLI with Bicep support. The commands below use Bash in an ephemeral
  Cloud Shell session; upload both files from `infra/` to the session home.

Select the intended subscription with `az account set --subscription <id>`.
Set `RESOURCE_GROUP` to the target group. Replace `<tested-full-commit-sha>`
with the SHA from a successful image publication before running the commands.
The existing deployment workflows target `rg-riskpilot-dev` and `riskpilot-app`;
update their targets if you later change these names.

```bash
RESOURCE_GROUP='rg-riskpilot-dev'
LOCATION='germanywestcentral'
IMAGE='ghcr.io/maxlaroof/riskpilot:<tested-full-commit-sha>'
```

`LOCATION` above is the existing installation's region. For a fresh installation,
select an allowed region with quota available; the clean test used `polandcentral`.
Use the same location for both templates.

Provision the environment and application. Review the preview before confirming:

```bash
az deployment group create \
  --name riskpilot-infra \
  --resource-group "$RESOURCE_GROUP" \
  --template-file ~/main.bicep \
  --parameters image="$IMAGE" location="$LOCATION" \
  --mode Incremental \
  --confirm-with-what-if \
  --proceed-if-no-change \
  --what-if-exclude-change-types Ignore \
  --query properties.provisioningState \
  --output tsv
```

Provision the identity and its application-scoped role after the application
exists. For a new installation, leave `existingRoleAssignmentName` empty to
use the template's deterministic name. When reapplying the current installation,
reuse its existing assignment GUID:

```bash
EXISTING_ROLE_ASSIGNMENT='d5f03419-5022-4916-b484-63531d914eea'

az deployment group create \
  --name riskpilot-github-identity \
  --resource-group "$RESOURCE_GROUP" \
  --template-file ~/github-identity.bicep \
  --parameters existingRoleAssignmentName="$EXISTING_ROLE_ASSIGNMENT" location="$LOCATION" \
  --mode Incremental \
  --confirm-with-what-if \
  --proceed-if-no-change \
  --what-if-exclude-change-types Ignore \
  --query properties.provisioningState \
  --output tsv
```

For a new installation, set `EXISTING_ROLE_ASSIGNMENT=''` instead of reusing
another installation's GUID. The identity template defaults to this repository's
immutable OIDC subject on `main`; adapt `githubSubject` for another repository
or branch.

The identity deployment outputs `azureClientId`, `azureTenantId` and
`azureSubscriptionId`. Configure them respectively as the GitHub repository
secrets `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` and `AZURE_SUBSCRIPTION_ID`.
Retrieve the outputs when needed:

```bash
az deployment group show \
  --name riskpilot-github-identity \
  --resource-group "$RESOURCE_GROUP" \
  --query properties.outputs \
  --output json
```

What-if may report a role-assignment change because it cannot resolve the
identity's `principalId` reference. Compare the scope, role and identity before
confirming. Other changes must be reviewed on their own merits.

After provisioning, run `Verify Azure OIDC` from `main`. A subsequent push to
`main` exercises the full tests, publication and deployment workflow. Verify
that the dashboard and its report downloads still work. Keep the local LLM
feature disabled on Azure.

## Experimental local AI

Install Ollama and download the model:

    ollama pull qwen2.5:3b

From the project directory, with Ollama running:

    RISKPILOT_LOCAL_LLM=1 conda run -n riskpilot python -m streamlit run app.py --server.port 8503

Open http://localhost:8503 and select Generate AI summary.
Without the environment variable, the feature stays disabled.
Ollama runs on the Mac; the Azure application cannot access its localhost.

The local AI reformulates the existing Python factual summary into a short
French paragraph for a beginner. It receives the fixed definitions and all
reported percentages; it is asked to retain their labels and signs without
adding calculations, forecasts or investment advice. The structured response
still copies the original named decimal metrics, which are validated.
The paragraph's percentage values are checked against the factual summary
using the existing number checker; missing, altered or additional percentage
values and unsupported digits are rejected. This check compares sets of
percentage values, so it does not prove that each value is attached to the
correct label, nor does it check repeated-value counts or financial meaning.
The response token allowance is 1024 to accommodate the metrics and paragraph.
The HTTP socket timeout is 240 seconds. The first CPU report test in GitHub
Actions timed out after 120 seconds while generation was progressing; a
the revised timeout subsequently passed real full-report generation in CI.

Manual local check on 2026-11-30: the revised task produced a paragraph with
performance and risk percentages rather than only a generic warning.
However, the accepted output collectively described VaR and ES as loss
thresholds. That wording is incorrect for ES, which is a tail mean loss.
The targeted check now rejects this observed collective-threshold wording
and selected explicit ES-as-threshold statements; it is not an exhaustive
semantic check. The feature remains a writing aid requiring human review;
its numerical acceptance must not be presented as semantic approval.
The user confirmed 98 targeted client/reporting/application tests passing.

Additional mocked reference cases cover selected claims about loss ceilings,
confidence as loss probability and guarantees of future performance, together
with correctly negated statements. These tests check the validation pipeline on
fixed examples; they do not measure live Ollama accuracy or provide exhaustive
semantic validation. Commentary remains experimental and may contain misleading
interpretations.

An earlier local three-scenario synthetic evaluation with qwen2.5:3b found an unsupported
market-wide conclusion from zero portfolio returns. At that stage the prompt was changed to explicitly
limit the data scope to the portfolio. The same three scenarios were rerun:
all passed the automatic checks and no market-wide state was inferred, but two
responses still used overly absolute wording. This small set was used to refine
the prompt, not as an independent benchmark; financial meaning still requires
review.

### Reference observations for AI review

`reporting.build_performance_observations(report)` derives two observations
from unrounded `cumulative_return` and `maximum_drawdown`, plus a fixed French
reference text. It performs no market-data lookup and does not modify the report.

| Metric condition | Reference observation |
| --- | --- |
| Cumulative return greater than zero | Positive historical cumulative return |
| Cumulative return less than zero | Negative historical cumulative return |
| Cumulative return equal to zero | Zero net return; intermediate fluctuations are unknown from this metric alone |
| Maximum drawdown less than zero | A decline from a previous peak occurred in the observed path |
| Maximum drawdown equal to zero | No such decline was observed; this does not establish absence of risk |

The drawdown calculation includes the initial portfolio value. Inputs must
be finite real numbers (excluding booleans); cumulative return cannot be below
-100%, drawdown must lie between -100% and zero, and its magnitude must cover
any net loss. Comparisons use the unrounded values, so a tiny nonzero return
may display as 0.00% while retaining a nonzero reference sign.

Tests derive metrics from increasing, declining and recovering return paths,
including zero net return with an interim drawdown, and check small nonzero
values and invalid inputs. These are deterministic reference tests, not live
LLM accuracy measurements. When `RISKPILOT_LOCAL_LLM=1`, Streamlit displays
the fixed Python reference beside the local AI commentary, before generation
and after a generation failure or rejected draft. With the flag absent,
the additional review panel is hidden. Report downloads remain available.
The export formats are unchanged; the helper does not validate
free-form commentary. If reference construction fails, an error is shown
and the AI generation button is withheld for that run.
Human review must still check signs, the peak-to-trough meaning of drawdown,
and the absence of unsupported risk rankings, forecasts or market claims.

The three manual SPY/IEF/QQQ trials on 2026-11-30 returned the same historical
limitations text, consistent with the existing prompt. A separate descriptive
prompt trial was not adopted: two outputs were rejected, and an accepted zero
case misinterpreted drawdown. The local AI task now uses the factual summary as its reformulation source.

## Crypto extension — verified on Azure after v2.0.0

The frozen `v2.0.0` release remains unchanged. This extension adds Yahoo Finance
`CRYPTOCURRENCY` search results alongside stocks and ETFs, with examples such
as `BTC-USD` and `ETH-USD`. They use the existing zero-weight add/remove flow,
manual allocations and data provider; no new paid service or dependency.
The user subsequently confirmed the crypto extension works on Azure after
commit `e34bbd9`; duplicate addition was reported as the remaining UI issue.
This covers spot price histories offered by the provider, not every asset,
wallet, exchange balance, derivative, bond, staking yield or tax calculation.

### Choose the portfolio calendar explicitly

Use **Portfolio calendar** in the sidebar:

- **Crypto only · 365 days/year** retains weekend prices and annualizes at
  365 observations. All shared prices must be on consecutive calendar dates;
  a missing day stops analysis rather than filling prices or silently changing
  the calendar. The risk horizon is one calendar day, and backtesting uses
  365 prior returns. Select a long enough history for backtesting.
- **Stocks / ETFs / mixed · 252 observations/year** is the default. It first
  intersects valid price dates across active holdings, then calculates returns.
  A Friday-to-Monday crypto move is therefore retained in Monday's interval;
  it is not dropped by differencing before alignment. No closed-market prices
  are invented. The assumed annualization is 252 shared observations; this
  is a modeling convention, not a calendar inferred from ticker spelling.
  Risk is reported per observed interval of variable calendar duration,
  not as a guaranteed one-calendar-day measure. Backtesting uses 252 intervals.

The app does not automatically classify a manually typed ticker or choose the
calendar for the user. For an all-crypto portfolio, explicitly select the
365-day mode. Zero-weight instruments do not affect calculations or calendars.
The model rebalances to selected weights on each shared observation date.
Crypto movements within excluded weekend dates are not separately modeled as
weekend portfolio observations or separate rebalancing events in mixed mode.
Daily stock and crypto closing prices can refer to different market time zones;
these are date-aligned daily histories, not synchronized intraday valuations.
Keep a common quotation currency: currency conversion is still not implemented.

New app reports record `periods_per_year`, `calendar_basis` and rebalancing
on observations in `assumptions`. The risk section, factual summary, TXT and
LLM prompt distinguish `one_calendar_day` from `one_observation_interval`.
Previously exported reports with `one_trading_day` remain supported. JSON
schema version remains 1.0; consumers must allow the documented assumption
fields and additional supported horizon values. Stored V1/V2 examples are
historical snapshots and are not rewritten.

Validation in a preparation copy: **206 tests passed**, including weekend
returns, a Friday-to-Monday 33.1% crypto move in a mixed input, gap rejection,
calendar-specific annualization/backtest windows, exports and LLM prompt
horizons. Real local Yahoo checks found Bitcoin crypto matches and downloaded
31 daily price rows for BTC/ETH (30 returns at 365), and SPY/BTC (21 common
returns at 252). These are provider connectivity checks, not investment
recommendations or financial validation. The user subsequently confirmed the
extension works on Azure; later duplicate-fix tests bring the current count to 210.

After deployment, verify an all-crypto portfolio with the 365-day option, then
a stock/crypto mix with the 252-observation option; inspect exported assumptions
and the factual/AI risk horizon. Only the normal website CI deploy is needed;
the Ollama image is unchanged. Before adding a GitHub link to a CV, ensure the
repository is actually public and review tracked files, dependencies/licensing
and presentation claims; a private repository cannot be viewed by recruiters
without access. Public visibility has not been changed by this patch.

Sources: [yfinance search](https://ranaroussi.github.io/yfinance/reference/api/yfinance.Search.html),
[yfinance download](https://ranaroussi.github.io/yfinance/reference/yfinance.functions.html),
[crypto/stock trading calendars](https://help.coinbase.com/en-gb/trading-and-funding/trading-hours-market-closures).

## Duplicate-add correction — verified on Azure

The user reported that adding an existing holding could leave an empty row
and require a full refresh. Search additions already had a duplicate guard,
but the dynamic editor also allowed free row creation. The correction makes
the table a fixed-row weight editor with read-only tickers: all additions go
through a controlled button, and removal uses the existing explicit control.

Search-based additions and **Add by ticker** share a normalized duplicate check
(case and outer whitespace ignored). A duplicate produces a visible error,
appends no row and keeps the editor/session intact, including edited weights.
An empty manual ticker is rejected without creating a row. To change the
allocation of an existing asset, edit its weight; do not add another row.
The manual fallback now lives under **Add by ticker** instead of a blank
editable table row. New valid holdings still start at 0%; no automatic
rebalancing or change to financial calculations is introduced.

Validation: **210 tests pass**, including repeated search/manual duplicates,
case/whitespace variants, blank input, preserved edited weights and a successful
addition in the same session after rejection. Exports remain available during
the duplicate error. The user subsequently confirmed duplicate prevention on Azure after commit
`62f1bd2`. No browser refresh is required to recover from the rejected addition.

## Version 2 — implementation record

The frozen V1 is tag `v1.0.0`, commit `b4c07ee`. V2 priorities requested on
2026-12-04 are a real site-accessible LLM, clearer holding selection and a
visual redesign. On 2026-12-07, image publication and real full-report generation
passed in GitHub Actions run 47917712639. Azure provisioning succeeded, but
site-to-model calls returned HTTP 404. The environment is confirmed **Express**
by the 2026-07-01 management API; it does not provide built-in service discovery.
The correction uses the generated public HTTPS URL with a secret-protected
gateway. Real generation from the public site was observed in the user's
2026-12-07 screenshot, independently of the Mac. This demonstrates deployment
and inference for that request, not general reliability or financial accuracy. See [Express capabilities](https://learn.microsoft.com/en-us/azure/container-apps/express-overview).

### Observed Azure LLM milestone — 2026-12-07

The protected image from commit `a2f799a` passed real generation in manual
workflow run `47927821150` and was published as
`ghcr.io/maxlaroof/riskpilot-llm@sha256:6d15dab4570d88449af71e46c83028af8791a0f695983e685558b105d7fe6c9a`.
The user then confirmed a full AI paragraph in the Azure website. Keys were
synchronized through Azure secrets and the client uses a secret reference.
The accepted paragraph still incorrectly grouped VaR and ES as loss thresholds,
despite separately giving the ES tail-mean definition. The next client revision
adds targeted rejection of that observed wording and clarifies the prompt.
It does not rewrite generated text silently or claim full semantic validation.
The Ollama image is unchanged by this prompt/validation correction; only the
normal website CI deployment is needed, followed by another site generation.
On 2026-12-09, the user supplied a new site paragraph with distinct VaR
threshold and ES tail-mean definitions, without the observed collective error.
This confirms that example after the targeted correction, not universal accuracy.
Stock/ETF search and add/remove were subsequently confirmed by the user on
Azure on 2026-12-09 (commit `0c2ea30`). The next lot prepares the dashboard design.

### Stock and ETF selection — prepared 2026-12-09

The portfolio form searches by company/fund name or Yahoo Finance ticker via
[yfinance Search](https://ranaroussi.github.io/yfinance/reference/api/yfinance.Search.html).
Results show the symbol, name, product type and exchange when available;
only stock (`EQUITY`) and ETF matches are offered. The default four ETFs are
examples, not a fixed investment universe. Search runs only on explicit submit,
requests at most ten quotes without news and uses a ten-second provider timeout;
successful results are cached for ten minutes. It uses the existing provider
and dependency, without a new paid service.

1. Enter a name or ticker and click **Search**.
2. Select the intended instrument and exchange, then **Add to portfolio**.
3. The new row starts at **0%**. Adjust weights in the table so the total is **100%**.
4. Use **Holdings to remove** and **Remove selected holdings** to delete rows.

Adding/removing rows preserves the current edited weights and never silently
rebalances the portfolio. Duplicate additions are refused. Empty or failed
searches clear stale results without deleting holdings; manual ticker entry
in the dynamic table remains available. Holdings are kept only in the current
Streamlit session, with no new persistent portfolio storage. A zero-weight
holding is not downloaded or included in calculations/exports until assigned
a positive weight. Existing allocation and historical-data checks still apply.

Search results are not a guarantee of available adjusted prices, common history
or product suitability. The search covers stocks/ETFs, not derivative or bond
pricing. Instruments should be quoted in the same currency; the model still
does not convert currencies. No financial formula or AI behavior is changed.

Validation: 192 automated tests pass in a copy, including add/remove with edited
weights, duplicate prevention, empty-portfolio recovery and search failures.
One live local query for `Apple` returned stock matches including `AAPL`, with
name and exchange; Azure search and add/remove were subsequently confirmed by the user on
2026-12-09 after the regular website CI deployment. No LLM image rebuild is needed.

### Dashboard design — prepared 2026-12-09

A native Streamlit navy/teal theme and four tabs replace the long single-page
layout. **Overview** opens on four performance cards, the shared return-date
range, and separate performance/drawdown charts. **Portfolio** contains the
existing search, editor and removal controls, concentration cards and a
horizontal allocation chart. **Risk & scenarios** groups daily risk cards,
expandable correlations/backtesting and the existing stress scenario.
**Reports & AI** contains the factual summary, exports and the AI commentary
in a full-width panel with the Python reference in an expander.
History and confidence controls are in the sidebar. Data tables remain
available in expandable sections. The UI remains English in this lot.

The theme is configured in `.streamlit/config.toml`, explicitly copied by the
website Dockerfile. It uses native [Streamlit theming](https://docs.streamlit.io/develop/concepts/configuration/theming)
and layout components, without CSS selectors, new dependencies or external
fonts/assets. Tabs and expanders organize rendering; they do not prevent
Streamlit from evaluating their contents. AI generation still requires the
existing explicit button click. No new cloud resources or LLM image changes.

Validation: 192 automated tests pass; analytical function calls/arguments
match the previous app. Local browser review with simulated prices confirms
the overview, portfolio, risk and report sections, with no production inference
invoked. Theme loading was observed in the local preview. The normal CI Docker
build/deployment and a user review of all four tabs on Azure remain required;
mobile rendering has not been specifically measured.

### Build the inference image locally

`deploy/llm/Dockerfile` packages Ollama 0.40.21, pinned by image digest,
and downloads `qwen2.5:3b` at build time. The weights live under
`/opt/ollama/models`, not a runtime download. A model manifest checksum,
model listing, license and required notice are stored under
`/opt/ollama/model-notices`. The model tag is resolved during the first build;
use the final image digest for deployment to preserve that exact result.
This image is for the noncommercial prototype under the model's Qwen Research
license. It does not contain project credentials or portfolio data.

From the RiskPilot root with Docker Desktop running:

```bash
docker build --platform linux/amd64 -t riskpilot-llm:local deploy/llm
docker image inspect riskpilot-llm:local --format '{{.Os}}/{{.Architecture}}'
```

The first build downloads several GB. The narrow `deploy/llm` context excludes
application files, local secrets and notebooks. On Apple Silicon the amd64
server runs under emulation; local timing is not an Azure performance forecast.
No inference API is exposed during the build. The temporary server is stopped
on success or failure; model licensing files are retained in the image.

To test the candidate locally with Azure's planned resource limits, in a
separate terminal (11435 avoids the native Ollama server on 11434):

```bash
export RISKPILOT_LLM_API_KEY=$(openssl rand -hex 32)
docker run --rm --platform linux/amd64 --name riskpilot-llm --cpus 2 --memory 4g --env RISKPILOT_LLM_API_KEY -p 127.0.0.1:11435:11434 riskpilot-llm:local
```

The gateway requires that runtime key (64 lowercase hexadecimal characters);
it refuses to start without it. `/healthz` exposes only a basic health response.
`GET /api/tags` and `POST /api/generate` require `Authorization: Bearer <key>`.
All other paths, including model administration, are blocked. Generation is
limited to one concurrent request per replica and request bodies to 128 KiB.
Ollama itself listens only on loopback port 11435 inside the container.
Use `RISKPILOT_OLLAMA_API_KEY` on the Python client with the same secret value.
Do not commit, print or paste the key into chat; use Azure secret references.
Press Ctrl+C in the container terminal to stop it. The public website can
still initiate inference; these backend controls are not a per-user quota or
an account spending cap. Never expose the old unauthenticated image publicly.

Local image verification on 2026-12-07: the preparation image built as
`linux/amd64`, size 5,360,652,698 bytes. With Docker capped at 2 CPU / 4 GiB,
the packaged model generated "Bonjour" in 21.84 seconds (including loading).
License, notice and manifest fingerprint files were present. This is a short
inference smoke check under Apple Silicon emulation, not an Azure latency
measurement, full-report test or financial-quality evaluation. The temporary
test container was stopped. This was the initial image, before the gateway correction.

### Publish the model image with GitHub Actions

After this workflow is committed, open **Actions → Publish LLM image → Run
workflow**, selecting `main`. It runs only on manual dispatch, not every push.
The repository is currently private: this build consumes GitHub Actions
minutes. Confirm remaining included minutes and the account spending settings
before manual execution; Azure credits do not pay for GitHub Actions.
It rebuilds the same image recipe on an amd64 GitHub runner, checks the packaged
model and license, tests missing-key rejection and blocked administration paths,
then calls the authenticated real generation pipeline on the repository's
example report with Docker limited to 2 CPU / 4 GiB. Publication occurs
only if the existing checks accept that generation. Failure stops publication;
it does not bypass validation or deploy a different model automatically.

The job uses the built-in `GITHUB_TOKEN` and `packages: write`, not a new secret.
On success, the job summary contains the immutable image reference under
`ghcr.io/maxlaroof/riskpilot-llm@sha256:...` for the later Azure what-if.
This native-runner generation check is not a financial-quality certification
or an Azure latency measurement. The previously tested local image remains
available as `riskpilot-llm:preparation`; the workflow creates a separate image
from the checked-out source and tags it with the workflow commit SHA.

New GHCR packages default to private. Before anonymous Azure pulls, open the
`riskpilot-llm` package settings and explicitly make this noncommercial prototype
image public, then verify an unauthenticated pull by digest. Do not copy a
personal GitHub token into Bicep or the website. Publication alone does not
create cloud resources or enable AI on the website.

Source: [GitHub Container registry documentation](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry).

### CPU inference backend — Express connection correction

`infra/llm.bicep` manages the separate `riskpilot-llm` app in `riskpilot-env`.
The original internal deployment succeeded but did not serve the site in the
Express environment. The revised template uses HTTPS external ingress to the
**authenticated gateway**, never to raw Ollama. It retains **2 vCPU / 4 GiB**
and **0–1 replica**. No new environment, storage, role or logging workspace is
added. Express controls actual request-driven scaling; do not infer a warm
instance or a measured cooldown from the template alone.

Deploy only the new gateway image with the required secure `apiKey` parameter,
a fresh `openssl rand -hex 32` value supplied securely. The template stores it
as an Azure Container App secret and injects `RISKPILOT_LLM_API_KEY` via a
secret reference. Configure the **same key** as a secret on `riskpilot-app`,
referenced by `RISKPILOT_OLLAMA_API_KEY`; use `ollamaOrigin` for its HTTPS URL.
Never change ingress on the old raw image to public. Verify the new image's
401 response without a key before enabling AI on the website. Do not copy any
key into source control, screenshots or chat. Rotate both apps together if a
key is disclosed. The local native Ollama workflow needs no key by default.

Readiness probes use `/healthz`. They do not prove model presence, real
inference latency or financial quality. Full-report generation from the public
site, including scale-from-zero behavior, is still an acceptance requirement.

**Budget estimate, retrieved 2026-12-06:** the official Retail Prices API
(`2023-01-01-preview`, EUR, Germany West Central) returned active rates of
EUR 0.000022 per vCPU-second and EUR 0.000003 per GiB-second.
At 2 vCPU / 4 GiB, `3600 * (2 * 0.000022 + 4 * 0.000003)` is **EUR 0.2016 per
active hour**, or EUR 2.016 for ten active hours, before the monthly free grant,
tax and any other metered charges. Startup, loading and scale-down delay can
extend billable time; this is not a per-answer quote or a spending cap.
The free grant is shared with the existing site, and other resources continue
to consume credit. The account showed EUR 89.71 remaining and spending limit
`On`; credit expiration has not been established. The initial LLM app has been
created and the protected gateway deployed. A site generation was observed;
Azure latency, reliability over multiple requests and actual usage remain
unmeasured.

Sources: [Retail Prices API](https://learn.microsoft.com/en-us/rest/api/cost-management/retail-prices/azure-retail-prices),
[Container Apps pricing](https://azure.microsoft.com/en-us/pricing/details/container-apps/),
[Ollama environment options](https://docs.ollama.com/faq).
The 3B model has a [Qwen Research license](https://ollama.com/library/qwen2.5:3b-instruct/blobs/b5c0e5cf74cf),
not Apache 2.0. Preserve its license and required notice when packaging model
weights for this noncommercial prototype; reassess licensing for commercial use.

### Server-side LLM configuration

| Variable | Meaning |
| --- | --- |
| `RISKPILOT_LLM_ENABLED` | `1` enables the AI panel; `0` disables it. Overrides the legacy flag when set. |
| `RISKPILOT_OLLAMA_URL` | Ollama server origin, default `http://127.0.0.1:11434`; `/api/generate` is appended by the client. |
| `RISKPILOT_OLLAMA_API_KEY` | Optional server-side Bearer key, required for the gateway; inject through an Azure secret reference. |
| `RISKPILOT_LOCAL_LLM` | Legacy panel flag, still supported when the new flag is absent. |

Remote origins require HTTPS and cannot include credentials, a path, query
or fragment. HTTP is accepted only for localhost/loopback. Set the origin in
server configuration, not in a portfolio input. The chosen server must expose
the Ollama generate API with the existing model available; this is not a
universal provider adapter. Prompt and financial validation are unchanged;
the socket timeout is 240 seconds. The UI now uses deployment-neutral generation labels while retaining
the financial-meaning warning. Existing Bicep defaults do not enable AI.

Local check, from the project directory with Ollama running:

```bash
RISKPILOT_LLM_ENABLED=1 conda run -n riskpilot python -m streamlit run app.py --server.port 8504
```

Tests exercise URL selection, rejection of invalid origins before networking,
and explicit enable/disable flag precedence using mocked services. A passing
suite does not establish acceptable cloud latency or semantic accuracy.
A real site response was subsequently observed on 2026-12-07. The next check
is a new site generation after the targeted ES correction; rejected outputs
must leave the Python factual summary available.

Before provisioning inference, confirm remaining student credits and spending
limit, regional quotas, model memory needs and measured response time. Ollama
supports [CPU-only Docker inference](https://github.com/ollama/ollama/blob/main/docs/docker.mdx).
For this confirmed Express environment, use the protected HTTPS gateway
described above; standard internal service discovery is unavailable. Preparing
or testing these files does not itself update cloud resources.
Student credit balance is available through the
[Microsoft-documented Sponsorships portal](https://learn.microsoft.com/en-us/azure/cost-management-billing/manage/azurestudents-subscription-disabled).

## After version 1 — optional improvements

These items are future work and will be selected on request; they do not
block the presentable prototype with its documented limitations.

- Expand input validation and test coverage.
- Evaluate local AI commentary systematically.
- Strengthen semantic validation beyond numerical checks.
- Extend operational diagnostics if needed; persistent log storage remains disabled.
- For future demonstrations, capture the exact running image SHA alongside sample dates.
