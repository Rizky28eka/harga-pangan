<div align="right">

**English** · [Bahasa Indonesia](README.id.md)

</div>

# Harga Pangan: food-price forecasting with a fair model comparison, spike alerts and a thesis pack

[![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)](#tech-stack)
[![DuckDB](https://img.shields.io/badge/DuckDB-FFF000?style=flat-square&logo=duckdb&logoColor=black)](#tech-stack)
[![PyTorch](https://img.shields.io/badge/PyTorch-EE4C2C?style=flat-square&logo=pytorch&logoColor=white)](#tech-stack)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](#tech-stack)

Harga Pangan imports commodity price series (for example chilli, shallots, rice), checks and cleans them under written rules, and forecasts prices days to weeks ahead with four model families trained and tested under one protocol. The best model per commodity and horizon drives a daily forecast on a dashboard, with spike alerts and a plain fallback when a model or the day's data fails. Every number in the thesis traces back to a recorded experiment, a data version and a random seed.

**Product form:** a data and machine-learning pipeline (Python) with a forecasting dashboard (Streamlit) and a full thesis documentation pack. It is not a web shop or a mobile app: the users are one researcher on a laptop and a few readers in a browser.

## Table of contents

- [Background](#background)
- [Roles and permissions](#roles-and-permissions)
- [Features](#features)
- [Benefits](#benefits)
- [Design reference](#design-reference)
- [Architecture](#architecture)
- [Tech stack](#tech-stack)
- [Data model](#data-model)
- [Key flows](#key-flows)
- [Security and reliability](#security-and-reliability)
- [Testing](#testing)
- [Development phases](#development-phases)
- [Customization](#customization)
- [Status](#status)
- [Getting started](#getting-started)
- [Author](#author)

## Background

Students who choose forecasting often train one model, test it with a random split that leaks the future, and report a single accuracy number. Small traders and food agencies see prices jump without warning, and the public price data they can get is full of gaps, unit changes and typos.

Food prices have weekly and yearly seasonality, holiday effects and sudden spikes after a crop failure or a supply disruption. That gives real material for discussion: when a naive model is enough, when a statistical model helps, and when a neural network genuinely earns its cost. A thesis with proper baselines, forward-only validation and a significance test is much easier to defend than one with a single score.

This product does not claim any accuracy in advance. Results are whatever the experiments produce on the client's data, and they are reported as they are.

## Roles and permissions

One client per installation, not multi-tenant. Roles are access control inside one project, enforced on the server side of the dashboard and the command line. Hiding a menu is never the control.

| Role | Who | Can | Cannot |
| --- | --- | --- | --- |
| **Admin** | The project owner (the student or the agency's data lead) | Everything: import batches, revoke a batch, correct or keep flagged outliers, set alert thresholds and channels, manage users, run backups and restores, edit the holiday calendar | Delete the audit log, edit a stored metric or a past forecast |
| **Researcher** | The person running experiments (often the same student) | Run and compare experiments, change model settings, trigger a recompute, export results and thesis figures | Change alert thresholds, manage users, delete import batches |
| **Reader** | A trader, an officer or a lecturer who only reads | View the dashboard, forecasts, alerts and the model comparison, export a forecast to CSV | Import data, run experiments, see the audit log, change any setting |

Every import, correction, revocation, threshold change and model selection is written to an append-only audit log with who, what, why and when.

## Features

**Data import and validation**
- Import from CSV or Excel with a schema check per file: a date, a commodity, a region, a price and a unit. A row fails if the date is unparseable, the price is not a positive number, or the unit is unknown.
- Dates must be unique per commodity and region. Duplicates with the same price are merged; duplicates with different prices reject the batch and list the conflicts so a human decides.
- Units are normalised to one unit (per kg, or per litre for oil). A conversion table is configuration, and an unknown unit never guesses a factor.
- Each import is a batch with a status (uploaded, validated, accepted, rejected, revoked). An accepted batch can be revoked later, and everything computed from it is marked stale and recomputed.
- Re-importing the same file does not duplicate rows: a content hash per batch detects it.
- Files are limited in size and type, and every rejected row is returned in a failed-rows report with the reason, so nothing is dropped silently.

**Cleaning and data quality**
- Gaps of up to 3 days (configurable) are filled by linear interpolation and each filled value is flagged. Longer gaps are never filled; that segment is excluded from training and the reason is recorded.
- Outliers are flagged when a value is more than 4 median absolute deviations from a rolling median. They are flagged, never deleted automatically: the admin decides to correct or keep, and the decision is stored as a correction with a reason.
- Price drops to zero or a sudden tenfold jump are treated as likely unit or typing errors and quarantined, not used.
- Every batch produces a quality report: percentage missing, number of filled and excluded days, outlier count, date range and the longest gap.
- Series that are too short for a horizon (not enough history for the first walk-forward fold) are reported as not forecastable instead of producing a number.

**Forecasting models**
- Mandatory baselines: naive (yesterday's price) and seasonal naive (same weekday last week). A model must beat these to be called useful.
- ARIMA or SARIMA with order selection by AIC within a bounded search, and stationarity tests (ADF and KPSS) recorded with the result.
- Prophet with weekly and yearly seasonality and a holiday calendar for Indonesian religious and national holidays as regressors.
- LSTM in PyTorch with a fixed input window, a small architecture that trains on CPU, early stopping on a validation slice taken from the end of the training data, and normalisation fitted on training data only.
- Horizons of 1, 7 and 28 days. One selected model per commodity and horizon, with the choice stored with the metrics that justified it.
- A model that fails to converge, or returns non-finite values, is excluded from that fold and the failure is recorded; it does not abort the whole experiment.

**Validation and metrics**
- Walk-forward validation with an expanding window; no shuffling, ever. The first fold size, the step and the number of folds are configuration.
- Metrics: MAPE, RMSE and MAE per horizon and per fold, then aggregated. MAPE is not computed on zero prices and the count of skipped points is reported.
- The Diebold-Mariano test (with the small-sample correction) states whether the difference between two models is significant at the configured level; "not significant" is a valid, reported outcome.
- Error analysis: the folds with the largest errors are linked to calendar events (holidays, known supply disruptions entered by the admin), so a discussion chapter can explain them.
- Every experiment stores its data version, configuration, library versions and seed, and two runs with the same inputs give the same metrics.

**Dashboard and alerts**
- Charts of actual price, forecast and an uncertainty band; pickers for commodity, region and time range (7 days, 30 days, 90 days, all); a table of the model used per commodity.
- A forecast made with a fallback model is marked clearly as a fallback, with the reason.
- Spike alerts: the forecast rises more than a percentage threshold within N days, or the actual price leaves the forecast band. A minimum gap between alerts prevents repeated messages for the same event, and an alert is closed when the price returns inside the band.
- Notifications by email or Telegram through adapters, each switchable off by configuration; the dashboard works with both off.
- Forecast export to CSV with the model, horizon and generation time in every row.

**Operations**
- A daily job fetches or reads the day's data, validates it, recomputes the forecast and evaluates alerts. If today's data has not arrived, the dashboard shows the last forecast and marks it as stale, with its age.
- Daily backup of the DuckDB file with retention, and a documented restore.

**Thesis documentation pack:** the walk-forward validation protocol, a four-model comparison table per horizon, significance test results, error analysis per event, the data dictionary and the scripts that produce every chart.

## Benefits

**For the student (thesis author):** a forecasting thesis with a fair comparison, leakage prevented by design and tested, results that can be repeated at the defence, and honest reporting when a simple model wins.

**For the client or the end reader:** early warning of price spikes that can be read without opening raw numbers, and a clear note when the forecast is stale or a fallback.

## Design reference

Follows `../../refrensi-design/web/dashboard/dashboard-atex-market-overview-dark.png`, chosen because it also shows price series with percentage change. What the image shows and what is borrowed: a dark theme with a grouped left sidebar, a breadcrumb and search field in the top bar, a 24H/7D/30D/All range picker as a segmented control, four large number cards with green and red deltas, a main chart with a Line/Candle/Depth switch, a "Top assets" list on the right, a "Market signals" panel with category tags (for spike alerts) and a "Recent activity" table (for forecast history). Green and red accents are used only for price direction.

## Architecture

```mermaid
flowchart LR
    A["CSV / Excel"] --> B["Validation + quality report"] --> C[("DuckDB")] --> D["Cleaning"]
    D --> E["Features + walk-forward split"]
    E --> F["Naive | ARIMA | Prophet | LSTM"]
    F --> G["Metrics"] --> H["MLflow"] --> I["Selected model"]
    I --> J["Daily forecast + alerts"]
    J --> K["Dashboard (Streamlit)"]
    J --> L["Email / Telegram"]
    I -. "fallback" .-> M["Naive forecast"] --> K
```

## Tech stack

The users are researchers on ordinary laptops and readers who view the dashboard in a browser. The data is daily series of thousands of rows, so no cluster is needed; what matters is a fast experiment loop, repeatability and visualisation. The skeleton keeps the core light and puts heavy libraries in optional extras.

| Layer | Technology | Why |
| --- | --- | --- |
| Users and devices | Researcher and reader: laptop without a special GPU | A small LSTM must train on CPU in minutes. |
| Language and data | Python 3.12 with pandas | The most complete time-series ecosystem. |
| Storage | DuckDB (one file per client) | Fast analytical queries without a database server. Not multi-tenant. |
| Classical models | statsmodels (ARIMA) and Prophet | Statistical baselines commonly cited in the literature. |
| Deep model | PyTorch (LSTM), CPU build | Full control over the window and leak-free normalisation. |
| Evaluation | scikit-learn and own walk-forward scripts | Explicit metrics and splits, easy to explain. |
| Dashboard | Streamlit with Plotly | Interactive UI without building a separate front end. |
| Tracking | Local MLflow | Every number in the thesis traces back to its experiment. |
| Notifications | SMTP email and a Telegram bot through an adapter | Can be switched off by configuration. |
| Tooling | uv, pytest, ruff, GitHub Actions | Reproducible environment, tests and lint on every push. |

## Data model

Commodity, Region, Price, ImportBatch, QualityReport, Correction, HolidayCalendar, Experiment, Model, Fold, Metric, SignificanceTest, Forecast, AlertRule, Alert, User, AuditLog.

## Key flows

- **Import:** uploaded, schema-checked, validated, quality report, then accepted or rejected with the reason; an accepted batch can be revoked and everything derived from it is recomputed.
- **Experiment:** cleaned data, walk-forward folds, four models trained per fold, metrics per fold, Diebold-Mariano test, model selection per commodity and horizon, results stored with seed and data version.
- **Daily forecast:** read today's data, validate, forecast with the selected model, fall back to naive on failure, evaluate alert rules, publish to the dashboard, notify.
- **Alert:** `open` when a rule fires, `suppressed` inside the minimum gap, `closed` when the price returns inside the band.

## Security and reliability

- Normalisation, feature selection and tuning use only each fold's training data; an automated test detects leakage by checking that no test timestamp is seen in training.
- Fixed random seeds and recorded data versions make experiments repeatable.
- If a model fails or today's data has not arrived, the dashboard falls back to the naive model or the last forecast and marks it as such.
- Authorisation is checked on the server for every dashboard action and command; roles come from configuration on the server.
- Import files are limited in size and type; no personal data is processed.
- Secrets (SMTP, Telegram token) live in environment variables, never in the repository, and the channels can be switched off.
- Daily backup of the DuckDB file with retention, and a restore that is actually tested.

## Testing

Unit tests for cleaning (a 3-day gap is filled, a 4-day gap is not); a no-leakage test on the walk-forward split; a reproduction test (two runs, same metrics); metrics checked against hand-calculated examples; the Diebold-Mariano test against a known case; schema validation with bad rows; revocation and recompute of a batch; dashboard behaviour with empty data and a single point; alerts do not repeat within the minimum gap; permission tests for each role; fallback tests when a model fails or data is late. Reported model metrics will be MAPE, RMSE and MAE per horizon; no figures exist yet and none are claimed.

## Development phases

1. Data import, validation and cleaning, with the quality report.
2. Naive and ARIMA models, the walk-forward framework and metrics.
3. Prophet and LSTM, significance tests and error analysis.
4. Dashboard, spike alerts, fallback, backups and reports.

## Customization

Name, logo and colours; the commodity and region list; data sources and unit conversions; forecast horizons; walk-forward settings; alert thresholds and minimum gap; the holiday calendar; and notification channels, all through configuration, not by changing the core code.

## Status

The project skeleton is installed with passing starter tests, lint and CI: configuration loading, a command line entry point, and a check that the core data stack (pandas and DuckDB) works. Features are not implemented yet, and no model has been trained or measured.

## Getting started

### Requirements

- Python 3.12+ and [uv](https://docs.astral.sh/uv/)

### Install and run the tests

```bash
git clone https://github.com/Rizky28eka/harga-pangan.git
cd harga-pangan
uv sync
cp .env.example .env
uv run pytest
uv run ruff check .
uv run harga-pangan
```

### Optional extras

The core install is light. Heavy libraries are optional and are not needed for the skeleton tests:

```bash
uv sync --extra models      # statsmodels, scikit-learn
uv sync --extra prophet     # Prophet (may need a C++ toolchain)
uv sync --extra dashboard   # Streamlit, Plotly
uv sync --extra tracking    # MLflow
```

For the LSTM, install the CPU build of PyTorch yourself, for example `uv pip install torch --index-url https://download.pytorch.org/whl/cpu`. The extras and PyTorch have not been installed or tested in the skeleton.

### Deployment

Containerisation is done by hand on the VPS by the owner and is not part of this repository.

## Author

**Rizky Eka Haryadi**  
[GitHub](https://github.com/Rizky28eka) · [LinkedIn](https://www.linkedin.com/in/rizky28eka/) · [Portfolio](https://heyeka.io)
