"""Declarative data-quality checks that return pass/fail results with evidence."""
from dataclasses import dataclass

import pandas as pd


@dataclass
class CheckResult:
    check: str
    passed: bool
    detail: str


def check_nulls(df: pd.DataFrame, columns, max_null_pct: float = 0.0) -> list[CheckResult]:
    out = []
    for col in columns:
        pct = 100 * df[col].isna().mean()
        out.append(CheckResult(f"nulls({col}) <= {max_null_pct}%", pct <= max_null_pct, f"{pct:.2f}% null"))
    return out


def check_duplicates(df: pd.DataFrame, key) -> CheckResult:
    key = [key] if isinstance(key, str) else list(key)
    dupes = int(df.duplicated(subset=key, keep=False).sum())
    return CheckResult(f"unique({', '.join(key)})", dupes == 0, f"{dupes} rows share a key")


def check_range(df: pd.DataFrame, column: str, min_value=None, max_value=None) -> CheckResult:
    s = df[column].dropna()
    bad = 0
    if min_value is not None:
        bad += int((s < min_value).sum())
    if max_value is not None:
        bad += int((s > max_value).sum())
    return CheckResult(f"range({column}) in [{min_value}, {max_value}]", bad == 0, f"{bad} rows out of range")


def check_freshness(df: pd.DataFrame, column: str, max_age_days: int, as_of=None) -> CheckResult:
    as_of = pd.Timestamp(as_of) if as_of is not None else pd.Timestamp.now()
    latest = pd.to_datetime(df[column]).max()
    age = (as_of - latest).days
    return CheckResult(f"freshness({column}) <= {max_age_days}d", age <= max_age_days, f"latest {latest.date()}, {age} days old")


def run_checks(df: pd.DataFrame, config: dict) -> list[CheckResult]:
    """Run checks from a dict like:
    {"key": ["order_id"], "not_null": ["order_id"], "ranges": {"quantity": [0, None]},
     "freshness": {"column": "order_date", "max_age_days": 2, "as_of": "2026-01-01"}}
    """
    results = []
    if "key" in config:
        results.append(check_duplicates(df, config["key"]))
    if "not_null" in config:
        results += check_nulls(df, config["not_null"])
    for col, (lo, hi) in config.get("ranges", {}).items():
        results.append(check_range(df, col, lo, hi))
    if "freshness" in config:
        f = config["freshness"]
        results.append(check_freshness(df, f["column"], f["max_age_days"], f.get("as_of")))
    return results
