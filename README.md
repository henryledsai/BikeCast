# BikeCast

**Project owner · [Henry Le](https://github.com/henryledsai)**

Python · Gradient boosting · Forecasting
[Open the dashboard](https://henryledsai.github.io/BikeCast/) · [Metrics](reports/metrics.json) · [Analysis](python/analysis.py) · [Mobile view](reports/390.png)

How much does a better demand forecast help when shortage and excess capacity have different costs?

Dự báo nhu cầu thuê xe 24 giờ tới. So sánh mô hình với cùng giờ tuần trước và khám phá chi phí giả định khi dự báo thừa hoặc thiếu.

[![BikeCast dashboard](docs/cover.png)](https://henryledsai.github.io/BikeCast/)

## Research notebook

[Explore the executed notebook](notebooks/study.ipynb) · [SQL](sql/) · [Dashboard source](frontend/)

![Evaluation and error analysis](reports/figures/evaluation.png)

Open the notebook on GitHub to inspect the outputs. To reproduce it locally, use the Python environment below, install `pip install -r notebooks/requirements.txt`, then run `jupyter lab notebooks/study.ipynb` from the repository root.

The Python modules live in `python/`. The pipeline assembles the HTML in `docs/` from the editable frontend and analysis results. Only the generated HTML is excluded from language counts.

## Findings

On 1,340 observed test hours, MAE fell from 71.47 rentals for the weekly lag and 63.93 for the four-week median to 45.19 for boosting. WAPE was 24.07%. [Hourly results](reports/forecast.csv)

The nominal 80% band covered 72.09% of observations. The model needs interval calibration. December 24 was the worst day at 121.19 MAE, and the simple weekly lag won on November 7. Holiday effects warrant separate testing.

## How it works

~~~mermaid
flowchart LR
  Hours --> Calendar --> Features
  Hours --> Lags --> Features
  Features --> WeeklyFit --> DailyForecast --> Costs
~~~

Reindex hourly observations before shifting. Leave 165 missing slots unknown. At midnight only calendar variables, lagged counts at 24 and 168–672 hours and history ending before the issue time are available. Weather observations and the two components of the target are excluded. Missing baseline lags fall back to the training median by hour. The previous four weeks provide four development folds. Weekly expanding fits update history daily, so earlier observed test days can inform later forecasts.

The point model uses Poisson histogram gradient boosting. Three additional quantile fits estimate P10, P50 and P90. Sort crossing quantiles before scoring. WAPE is total absolute error divided by total observed demand. Cost is c times positive shortage plus positive excess, using rounded capacities. The slider compares fixed policies on the selected date. Ratios are hypothetical.

## Run locally

Open `docs/index.html` in a browser for the interactive snapshot. The EN/VI switch changes the interface language. The public site runs locally in the browser without a server or analytics.

To reproduce the study, use Python 3.12 in a clean environment, from the repository root.

~~~sh
python -m venv .venv
# Linux or macOS
source .venv/bin/activate
# On Windows PowerShell, use .venv\Scripts\Activate.ps1 instead
python pipeline.py setup
python pipeline.py all
python pipeline.py demo
~~~

Open http://127.0.0.1:8044 and stop with Ctrl+C. The all command verifies source checksums, runs the analysis, writes reports and the standalone page, then runs pytest. For separate steps, use `python pipeline.py data`, `python pipeline.py build` or `python pipeline.py test`. Timing varies with hardware. The checked-in snapshot was built on a Linux CPU.

Predictions span eight Monday–Sunday weeks from 5 November to 30 December 2012. Peak hours are 07–09 and 16–18. The reports include pinball losses, cost scenarios, hourly and working-day splits.

For optional browser tests, install Node.js 20+, run `npm install --no-save playwright`, `npx playwright install chromium` and `node tests/ui.cjs`. The test serves docs on a loopback port and refreshes the screenshots. GitHub Pages serves the docs folder on main. The lightweight CI template is in [ci/check.yml](ci/check.yml).

## Sources and scope

[H. Fanaee-T, UCI Bike Sharing](https://doi.org/10.24432/C5W894), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Derived forecasts. Rentals measure realized demand and do not identify stockouts or individual station inventory.

Versions, input hashes and sources are in [requirements.txt](requirements.txt) and [project.json](project.json). Typography uses [Manrope](frontend/manrope.txt).
