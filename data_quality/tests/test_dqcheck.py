import numpy as np
import pytest
from dqcheck import (
    check_duplicates,
    check_freshness,
    check_nulls,
    check_range,
    profile,
    run_checks,
)
from dqcheck.__main__ import main

import pandas as pd


@pytest.fixture
def df():
    return pd.DataFrame({
        "order_id": [1, 2, 2, 4, 5],
        "qty": [1, 2, -1, 3, 100],
        "city": ["A", None, "B", "B", None],
        "order_date": pd.to_datetime(["2026-01-01", "2026-01-02", "2026-01-03", "2026-01-04", "2026-01-05"]),
    })


def test_profile_counts(df):
    p = profile(df).set_index("column")
    assert p.loc["city", "nulls"] == 2
    assert p.loc["city", "null %"] == 40.0
    assert p.loc["order_id", "distinct"] == 4
    assert p.loc["qty", "outliers (IQR)"] == 1
    assert profile(df).iloc[0]["column"] == "city"  # worst null share first


def test_checks(df):
    assert not check_duplicates(df, "order_id").passed
    assert check_duplicates(df, ["order_id", "qty"]).passed
    assert [r.passed for r in check_nulls(df, ["order_id", "city"])] == [True, False]
    assert check_range(df, "qty", 0, None).detail == "1 rows out of range"
    assert check_freshness(df, "order_date", 2, as_of="2026-01-06").passed
    assert not check_freshness(df, "order_date", 2, as_of="2026-01-20").passed


def test_run_checks_from_config(df):
    res = run_checks(df, {"key": ["order_id"], "not_null": ["qty"], "ranges": {"qty": [0, 50]}})
    assert [r.passed for r in res] == [False, True, False]


def test_cli_exit_code_and_report(df, tmp_path):
    path = tmp_path / "orders.csv"
    df.to_csv(path, index=False)
    out = tmp_path / "report.md"
    assert main([str(path), "--key", "order_id", "-o", str(out)]) == 1
    assert "❌" in out.read_text()
    assert main([str(path), "--not-null", "order_id,qty"]) == 0


def test_profile_handles_empty_and_all_null():
    p = profile(pd.DataFrame({"x": [np.nan, np.nan]}))
    assert p.loc[0, "null %"] == 100.0
