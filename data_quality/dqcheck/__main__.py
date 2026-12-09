"""CLI: python -m dqcheck data.csv [--key id] [--not-null a,b] [--range col:min:max] [--fresh col:days] [-o report.md]

Exits with code 1 if any check fails, so it can gate a pipeline step or CI job.
"""
import argparse
import sys

import pandas as pd

from .checks import run_checks
from .profile import profile
from .report import to_markdown


def parse_range(text: str):
    col, lo, hi = text.split(":")
    return col, [float(lo) if lo else None, float(hi) if hi else None]


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="dqcheck", description=__doc__)
    p.add_argument("path", help="CSV or Parquet file")
    p.add_argument("--key", help="comma-separated key columns that must be unique")
    p.add_argument("--not-null", help="comma-separated columns that must have no nulls")
    p.add_argument("--range", action="append", default=[], help="col:min:max (either side may be empty)")
    p.add_argument("--fresh", help="date_col:max_age_days")
    p.add_argument("--as-of", help="reference date for freshness (default: now)")
    p.add_argument("-o", "--output", help="write the markdown report here")
    a = p.parse_args(argv)

    df = pd.read_parquet(a.path) if a.path.endswith(".parquet") else pd.read_csv(a.path)
    config = {}
    if a.key:
        config["key"] = a.key.split(",")
    if a.not_null:
        config["not_null"] = a.not_null.split(",")
    if a.range:
        config["ranges"] = dict(parse_range(r) for r in a.range)
    if a.fresh:
        col, days = a.fresh.split(":")
        config["freshness"] = {"column": col, "max_age_days": int(days), "as_of": a.as_of}

    results = run_checks(df, config)
    report = to_markdown(a.path, df, profile(df), results)
    if a.output:
        with open(a.output, "w") as f:
            f.write(report)
    print(report)
    return 0 if all(r.passed for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
