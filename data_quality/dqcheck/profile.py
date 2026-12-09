"""Column profile: type, nulls, distinct values, ranges and IQR outliers.

Grew out of legacy_null_distinct_count.py, the helper I used for quick null/distinct checks.
"""
import pandas as pd


def _outliers(s: pd.Series) -> int:
    """Count values outside 1.5 x IQR (numeric columns only)."""
    s = s.dropna()
    if s.empty:
        return 0
    q1, q3 = s.quantile([0.25, 0.75])
    iqr = q3 - q1
    return int(((s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)).sum())


def profile(df: pd.DataFrame) -> pd.DataFrame:
    """One row per column, sorted by null share (worst first)."""
    n = len(df)
    rows = []
    for col in df.columns:
        s = df[col]
        nulls = int(s.isna().sum())
        numeric = pd.api.types.is_numeric_dtype(s) and not pd.api.types.is_bool_dtype(s)
        rows.append({
            "column": col,
            "dtype": str(s.dtype),
            "nulls": nulls,
            "null %": round(100 * nulls / n, 2) if n else 0.0,
            "distinct": int(s.nunique(dropna=True)),
            "distinct % of non-null": round(100 * s.nunique() / (n - nulls), 2) if n - nulls else 0.0,
            "min": s.min() if numeric or pd.api.types.is_datetime64_any_dtype(s) else None,
            "max": s.max() if numeric or pd.api.types.is_datetime64_any_dtype(s) else None,
            "outliers (IQR)": _outliers(s) if numeric else None,
            "top value": s.mode(dropna=True).iloc[0] if s.notna().any() else None,
        })
    return pd.DataFrame(rows).sort_values(["null %", "column"], ascending=[False, True]).reset_index(drop=True)
