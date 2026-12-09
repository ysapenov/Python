import numpy as np
import pandas as pd
import pytest

from retail_forecast.backtest import bias, rolling_backtest, score, wape
from retail_forecast.features import add_features, weekly_units
from retail_forecast.generate_data import generate
from retail_forecast.models import LightGBMModel, SeasonalNaive


@pytest.fixture(scope="module")
def weekly():
    return weekly_units(generate(days=140))


def test_generator_is_deterministic():
    a, b = generate(days=10), generate(days=10)
    pd.testing.assert_frame_equal(a, b)


def test_weekly_has_every_series_every_week(weekly):
    counts = weekly.groupby(["store_id", "category"]).size()
    assert counts.nunique() == 1
    assert len(counts) == 30


def test_features_use_only_the_past(weekly):
    df = add_features(weekly)
    s = df[(df.store_id == 1) & (df.category == "Denim")].reset_index(drop=True)
    assert s.loc[5, "lag_1"] == s.loc[4, "units"]
    assert s.loc[8, "rolling_mean_4"] == pytest.approx(s.loc[4:7, "units"].mean())


def test_metrics():
    assert wape([10, 10], [8, 12]) == pytest.approx(0.2)
    assert bias([10, 10], [12, 12]) == pytest.approx(0.2)


def test_backtest_shapes_and_scores(weekly):
    df = add_features(weekly)
    res = rolling_backtest(df, [SeasonalNaive, LightGBMModel], n_weeks=2)
    assert set(res.model) == {"Naive (last week)", "LightGBM"}
    assert len(res) == 2 * 2 * 30
    assert (res.forecast >= 0).all()
    table = score(res)
    assert np.isfinite(table["WAPE %"]).all()
