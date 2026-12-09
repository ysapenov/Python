"""Turn order lines into a weekly series per store and category, then add model features."""
import pandas as pd

KEYS = ["store_id", "category"]


def weekly_units(lines: pd.DataFrame) -> pd.DataFrame:
    """Net units sold per store, category and ISO week (completed orders only)."""
    df = lines[lines["status"] == "completed"].copy()
    df["week"] = pd.to_datetime(df["date"]).dt.to_period("W-SUN").dt.start_time
    weekly = df.groupby(KEYS + ["week"], as_index=False)["quantity"].sum().rename(columns={"quantity": "units"})
    # Fill weeks with no sales so every series has every week.
    full = pd.MultiIndex.from_product(
        [weekly[k].unique() for k in KEYS] + [sorted(weekly["week"].unique())], names=KEYS + ["week"]
    )
    weekly = weekly.set_index(KEYS + ["week"]).reindex(full, fill_value=0).reset_index()
    # The first and last weeks are partial (the year starts on a Wednesday), so drop them.
    weeks = sorted(weekly["week"].unique())
    return weekly[weekly["week"].between(weeks[1], weeks[-2])].reset_index(drop=True)


def add_features(weekly: pd.DataFrame, lags=(1, 2, 3, 4), windows=(4, 8)) -> pd.DataFrame:
    """Lag, rolling-mean and calendar features. Every feature uses only past weeks (no leakage)."""
    df = weekly.sort_values(KEYS + ["week"]).copy()
    g = df.groupby(KEYS)["units"]
    for lag in lags:
        df[f"lag_{lag}"] = g.shift(lag)
    for w in windows:
        df[f"rolling_mean_{w}"] = g.transform(lambda s, w=w: s.shift(1).rolling(w).mean())
    df["week_of_year"] = df["week"].dt.isocalendar().week.astype(int)
    df["month"] = df["week"].dt.month
    df["is_peak_season"] = df["month"].isin([11, 12]).astype(int)
    df["store_id"] = df["store_id"].astype("category")
    df["category"] = df["category"].astype("category")
    return df


FEATURES = [
    "store_id", "category", "lag_1", "lag_2", "lag_3", "lag_4",
    "rolling_mean_4", "rolling_mean_8", "week_of_year", "month", "is_peak_season",
]
