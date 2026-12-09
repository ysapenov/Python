"""Forecasting models behind one interface: fit(train) then predict(test)."""
import lightgbm as lgb

import pandas as pd

from .features import FEATURES, KEYS


class SeasonalNaive:
    """Forecast = the same series' value one week earlier (lag_1). The baseline to beat."""

    name = "Naive (last week)"

    def fit(self, train: pd.DataFrame) -> "SeasonalNaive":
        return self

    def predict(self, test: pd.DataFrame) -> pd.Series:
        return test["lag_1"]


class MovingAverage:
    """Forecast = mean of the previous 4 weeks."""

    name = "4-week moving average"

    def fit(self, train: pd.DataFrame) -> "MovingAverage":
        return self

    def predict(self, test: pd.DataFrame) -> pd.Series:
        return test["rolling_mean_4"]


class LightGBMModel:
    """Global gradient-boosted model across all store x category series."""

    name = "LightGBM"

    def __init__(self, **params):
        defaults = {"n_estimators": 300, "learning_rate": 0.03, "num_leaves": 15, "min_child_samples": 10,
                        "subsample": 0.8, "subsample_freq": 1, "colsample_bytree": 0.8, "random_state": 42, "verbose": -1}
        self.model = lgb.LGBMRegressor(**{**defaults, **params})

    def fit(self, train: pd.DataFrame) -> "LightGBMModel":
        train = train.dropna(subset=FEATURES)
        self.model.fit(train[FEATURES], train["units"], categorical_feature=KEYS)
        return self

    def predict(self, test: pd.DataFrame) -> pd.Series:
        return pd.Series(self.model.predict(test[FEATURES]), index=test.index).clip(lower=0)
