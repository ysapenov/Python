# Python for data and ML

[![CI](https://github.com/ysapenov/Python/actions/workflows/ci.yml/badge.svg)](https://github.com/ysapenov/Python/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![LightGBM](https://img.shields.io/badge/LightGBM-forecasting-9ACD32)
![pandas](https://img.shields.io/badge/pandas-data-150458?logo=pandas&logoColor=white)

This repo holds three self-contained Python projects, from ML forecasting to data-quality tooling to LLM research. Each one has tests, and they all run in CI.

| Project | What it shows | Highlights |
|---|---|---|
| [**Retail demand forecasting**](#retail-demand-forecasting) | ML for business planning | LightGBM beats naive baselines: **27.5% vs 36.6% WAPE** on a 12-week backtest |
| [**dqcheck: data-quality toolkit**](#dqcheck-data-quality-toolkit) | Data engineering hygiene | Profiles any CSV or Parquet file, runs checks, writes a report, and exits non-zero so it can gate a pipeline |
| [**mmPISA research code**](#mmpisa-research-code) | LLM evaluation at scale | Code behind the [mmPISA-bench](https://github.com/ysapenov/mmPisa-bench) paper: **107,500** model evaluations in 43 languages |

```bash
pip install -r requirements.txt
cd forecasting && pytest -q tests && python run_forecast.py
cd ../data_quality && pytest -q tests && python -m dqcheck examples/orders_sample.csv --key order_line_id
```

---

## Retail demand forecasting

[`forecasting/`](forecasting/) predicts **next week's units for every store × category** (30 series) on the same synthetic retail data as my [dbt](https://github.com/ysapenov/dbt) and [SQL](https://github.com/ysapenov/SQL) repos. A rolling-origin backtest over the last 12 weeks retrains on all prior weeks and forecasts one week ahead, the same way it would run in production.

| Model | WAPE % | Bias % | MAE (units) |
|:--|--:|--:|--:|
| **LightGBM** (global model, lag + rolling + calendar features) | **27.5** | −2.7 | **6.23** |
| 4-week moving average | 30.8 | −6.0 | 6.99 |
| Naive (last week) | 36.6 | −2.9 | 8.29 |

![Actual vs forecast](forecasting/figures/backtest.png)

<details>
<summary>Feature importance</summary>

![Feature importance](forecasting/figures/feature_importance.png)

The model leans on recent levels: 4- and 8-week rolling means, plus lags. `is_peak_season` gets no weight because the training data holds no earlier November or December. With a second year of history, that flag would carry the holiday lift.
</details>

**Design choices**
- **WAPE** as the headline metric, because it is volume-weighted and stays defined on zero-sales weeks, unlike MAPE. Bias is reported separately, so steady under-forecasting can't hide.
- **Leakage-safe features:** every lag and rolling window is shifted, and a test checks it.
- **One global model** across all series, with store and category as categorical features, instead of 30 small models.

| File | Role |
|---|---|
| `retail_forecast/generate_data.py` | Deterministic synthetic order lines |
| `retail_forecast/features.py` | Weekly aggregation, gap filling, lag, rolling and calendar features |
| `retail_forecast/models.py` | Naive, moving average and LightGBM behind one `fit` / `predict` interface |
| `retail_forecast/backtest.py` | Rolling-origin backtest, WAPE, bias and MAE |
| `run_forecast.py` | Runs everything and writes `results.md` and the figures |

## dqcheck: data-quality toolkit

[`data_quality/`](data_quality/) is a small package that grew out of the null and distinct-count helper I kept copying between notebooks.

```bash
python -m dqcheck orders.csv --key order_line_id --not-null store_id,category \
    --range quantity:1: --range unit_price:0: --fresh date:3 -o report.md
```

Run on a sample with planted problems, it catches all three: duplicate lines from a re-sent batch, missing categories, and negative quantities. See the [full report](data_quality/examples/orders_sample_report.md).

| | Check | Detail |
|---|---|---|
| ❌ | `unique(order_line_id)` | 6 rows share a key |
| ✅ | `nulls(store_id) <= 0.0%` | 0.00% null |
| ❌ | `nulls(category) <= 0.0%` | 2.39% null |
| ❌ | `range(quantity) in [1.0, None]` | 2 rows out of range |
| ✅ | `range(unit_price) in [0.0, None]` | 0 rows out of range |
| ✅ | `freshness(date) <= 3d` | latest 2025-01-11, 2 days old |

- `profile(df)` gives per-column type, null %, distinct %, min and max, IQR outliers and the top value
- `run_checks(df, config)` runs declarative checks (unique key, not-null, range, freshness), so you can use it from Python as well as the CLI
- The exit code is `1` when any check fails, which makes it a drop-in gate for CI or an orchestrator task
- Also in the folder: `dedupe_ui.ipynb`, a Microsoft Fabric notebook that deduplicates person records in a Lakehouse table

## mmPISA research code

[`mmpisa/`](mmpisa/) holds the research pipeline behind [mmPISA-bench](https://github.com/ysapenov/mmPisa-bench) ([arXiv 2606.07069](https://arxiv.org/abs/2606.07069)). The benchmark repo has the dataset, and this folder has the code that built and evaluated it:

```mermaid
flowchart LR
    A[OECD PISA site<br/>43 languages] -->|scraping.py<br/>Playwright| B[Raw text]
    B -->|line_align*.py| C[Aligned questions]
    C -->|translation_*.py| D[Human + machine sets]
    D -->|PISAqa*.ipynb<br/>OpenAI + Anthropic APIs| E[107,500 graded answers]
    E -->|analysis/analyze_results.py| F[Tables + figures]
```

| Model | Effort | Accuracy, human translation | Accuracy, machine translation |
|---|---|---:|---:|
| Claude Opus 4.5 | high | **96.0%** | **97.4%** |
| GPT-5.1 | high | 95.0% | 96.1% |
| GPT-5.1 | none | 81.4% | 82.6% |

Full grid: [`mmpisa/analysis/summary.md`](mmpisa/analysis/summary.md) · charts: [`mmpisa/analysis/figures/`](mmpisa/analysis/figures/)
