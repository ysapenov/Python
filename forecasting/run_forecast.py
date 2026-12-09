"""Generate data, backtest three models over the last 12 weeks, and write results + figures.

Usage (from the repo root): python forecasting/run_forecast.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from retail_forecast.backtest import rolling_backtest, score
from retail_forecast.features import FEATURES, add_features, weekly_units
from retail_forecast.generate_data import generate
from retail_forecast.models import LightGBMModel, MovingAverage, SeasonalNaive

import pandas as pd

HERE = Path(__file__).resolve().parent
FIG = HERE / "figures"
FIG.mkdir(exist_ok=True)
BLUE, ORANGE, AQUA, TEXT, MUTED, GRID = "#257de0", "#f47230", "#00b894", "#191919", "#666666", "#e6e6e6"
COLORS = {"LightGBM": BLUE, "Naive (last week)": ORANGE, "4-week moving average": AQUA}


def style(ax):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.spines["left"].set_color(GRID)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def main():
    weekly = weekly_units(generate())
    df = add_features(weekly)
    results = rolling_backtest(df, [SeasonalNaive, MovingAverage, LightGBMModel], n_weeks=12)
    table = score(results)
    print(table.to_string(index=False))

    # Chart 1: total units, actual vs each model's forecast over the backtest weeks.
    total = results.groupby(["model", "week"], as_index=False)[["units", "forecast"]].sum()
    hist = weekly.groupby("week", as_index=False)["units"].sum()
    fig, ax = plt.subplots(figsize=(8, 4), dpi=150)
    ax.plot(hist.week, hist.units, color=TEXT, linewidth=2)
    ax.annotate("Actual", (hist.week.iloc[-1], hist.units.iloc[-1]), xytext=(6, 0),
                textcoords="offset points", va="center", fontsize=9, color=TEXT)
    for name in ["LightGBM", "4-week moving average"]:
        s = total[total.model == name]
        ax.plot(s.week, s.forecast, color=COLORS[name], linewidth=2, linestyle="--")
        ax.annotate(name, (s.week.iloc[-1], s.forecast.iloc[-1]), xytext=(6, -10 if name != "LightGBM" else 8),
                    textcoords="offset points", va="center", fontsize=9, color=TEXT)
    ax.axvspan(total.week.min(), total.week.max(), color="#f3f3f3", zorder=0)
    ax.text(total.week.min(), ax.get_ylim()[1], "  12-week backtest", va="top", fontsize=8, color=MUTED)
    ax.set_ylabel("Units sold per week, all stores", color=MUTED, fontsize=9)
    ax.set_title("Weekly demand: actual vs forecast", loc="left", fontsize=11, color=TEXT)
    ax.set_xlim(right=hist.week.max() + pd.Timedelta(weeks=7))
    style(ax)
    fig.tight_layout()
    fig.savefig(FIG / "backtest.png")
    plt.close(fig)

    # Chart 2: LightGBM feature importance (gain).
    model = LightGBMModel().fit(df[df.week < results.week.min()])
    imp = pd.Series(model.model.booster_.feature_importance("gain"), index=FEATURES).sort_values()
    imp = 100 * imp / imp.sum()
    fig, ax = plt.subplots(figsize=(6, 4), dpi=150)
    ax.barh(imp.index, imp.values, color=BLUE, height=0.6)
    ax.set_xlabel("Share of total gain (%)", color=MUTED, fontsize=9)
    ax.set_title("What drives the LightGBM forecast", loc="left", fontsize=11, color=TEXT)
    style(ax)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    fig.tight_layout()
    fig.savefig(FIG / "feature_importance.png")
    plt.close(fig)

    (HERE / "results.md").write_text(
        "# Backtest results\n\nRolling origin, last 12 weeks, 30 series (6 stores x 5 categories).\n\n"
        + table.to_markdown(index=False) + "\n"
    )


if __name__ == "__main__":
    main()
