import pandas as pd


def to_markdown(name: str, df: pd.DataFrame, prof: pd.DataFrame, results) -> str:
    passed = sum(r.passed for r in results)
    lines = [f"# Data-quality report: `{name}`", "",
             f"{len(df):,} rows × {df.shape[1]} columns. Checks: **{passed}/{len(results)} passed**.", ""]
    if results:
        lines += ["## Checks", "", "| | Check | Detail |", "|---|---|---|"]
        lines += [f"| {'✅' if r.passed else '❌'} | `{r.check}` | {r.detail} |" for r in results]
        lines.append("")
    lines += ["## Column profile", "", prof.astype(object).where(prof.notna(), "").to_markdown(index=False), ""]
    return "\n".join(lines)
