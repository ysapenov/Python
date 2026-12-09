"""Rolling-origin backtest: for each of the last N weeks, train on everything before it and forecast it."""
import numpy as np

import pandas as pd


def wape(actual, forecast) -> float:
    """Weighted absolute percentage error: sum(|error|) / sum(actual). Robust to zero weeks."""
    actual, forecast = np.asarray(actual, float), np.asarray(forecast, float)
    return float(np.abs(actual - forecast).sum() / actual.sum())


def bias(actual, forecast) -> float:
    """Total forecast minus total actual, as a share of actual. Positive = over-forecasting."""
    actual, forecast = np.asarray(actual, float), np.asarray(forecast, float)
    return float((forecast.sum() - actual.sum()) / actual.sum())


def rolling_backtest(df: pd.DataFrame, model_factories, n_weeks: int = 12) -> pd.DataFrame:
    """Return one row per (model, test week, series) with actual and forecast units."""
    df = df.dropna(subset=["lag_4", "rolling_mean_8"])
    weeks = sorted(df["week"].unique())
    results = []
    for test_week in weeks[-n_weeks:]:
        train = df[df["week"] < test_week]
        test = df[df["week"] == test_week]
        for make in model_factories:
            model = make().fit(train)
            out = test[["week", "store_id", "category", "units"]].copy()
            out["forecast"] = model.predict(test).values
            out["model"] = model.name
            results.append(out)
    return pd.concat(results, ignore_index=True)


def score(results: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for name, g in results.groupby("model", sort=False):
        rows.append({"model": name, "WAPE %": round(100 * wape(g.units, g.forecast), 1),
                     "bias %": round(100 * bias(g.units, g.forecast), 1),
                     "MAE (units)": round(float((g.units - g.forecast).abs().mean()), 2)})
    return pd.DataFrame(rows).sort_values("WAPE %").reset_index(drop=True)
