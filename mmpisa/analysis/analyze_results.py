"""Summarize the mmPISA-bench evaluation runs and draw the README figures.

Reads every result CSV under research/ ("Claude results" and "GPT results"),
then writes:
  analysis/summary.md       accuracy and token tables
  analysis/figures/*.png    charts used in the README

Usage (from the repo root): python mmpisa/analysis/analyze_results.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RESEARCH = ROOT / "research"
OUT = ROOT / "analysis"
FIG = OUT / "figures"
FIG.mkdir(parents=True, exist_ok=True)

BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
TEXT, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
MODEL_LABEL = {
    "gpt-5.1-2025-11-13": "GPT-5.1",
    "claude-opus-4-5-20251101": "Claude Opus 4.5",
    "claude-haiku-4-5-20251001": "Claude Haiku 4.5",
}
MODEL_COLOR = {"GPT-5.1": BLUE, "Claude Opus 4.5": ORANGE, "Claude Haiku 4.5": AQUA}
EFFORT_ORDER = ["none", "default", "low", "medium", "high"]


def load() -> pd.DataFrame:
    files = list((RESEARCH / "Claude results").glob("llm_eval_results_Claude-*.csv"))
    files += list((RESEARCH / "GPT results").glob("llm_eval_results_GPT5-1-*-all*.csv"))
    frames = []
    for f in files:
        if "MEF" in f.name:  # small side experiment, not part of the main grid
            continue
        df = pd.read_csv(f)
        df["translation"] = "machine" if "Machine" in f.name else "human"
        frames.append(df)
    df = pd.concat(frames, ignore_index=True)
    df["model"] = df["model_name"].map(MODEL_LABEL).fillna(df["model_name"])
    df["is_correct"] = df["is_correct"].astype(bool)
    return df


def style(ax):
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=9, length=0)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def fig_effort(df):
    """Accuracy by reasoning effort, one line per model (human translations)."""
    d = df[df.translation == "human"]
    acc = d.groupby(["model", "effort"]).is_correct.mean().reset_index()
    fig, ax = plt.subplots(figsize=(7, 4), dpi=150)
    order = ["none", "low", "medium", "high"]
    for model in ["GPT-5.1", "Claude Opus 4.5"]:
        s = acc[acc.model == model].set_index("effort").reindex(order).dropna()
        x = [order.index(e) for e in s.index]
        ax.plot(x, s.is_correct * 100, color=MODEL_COLOR[model], linewidth=2, marker="o", markersize=7)
        ax.annotate(f"{model}  {s.is_correct.iloc[-1] * 100:.1f}%", (x[-1], s.is_correct.iloc[-1] * 100),
                    xytext=(8, 0), textcoords="offset points", va="center", fontsize=9, color=TEXT)
    ax.set_xticks(range(len(order)), order)
    ax.set_xlim(-0.3, len(order) + 0.6)
    ax.set_ylabel("Accuracy (%)", color=MUTED, fontsize=9)
    ax.set_xlabel("Reasoning effort", color=MUTED, fontsize=9)
    ax.set_title("More reasoning effort, higher accuracy, with diminishing returns", loc="left", fontsize=11, color=TEXT)
    style(ax)
    ax.grid(axis="x", visible=False)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    fig.tight_layout()
    fig.savefig(FIG / "accuracy_by_effort.png")
    plt.close(fig)


def fig_language(df):
    """Mean accuracy per language across all runs, sorted."""
    acc = df.groupby("language").is_correct.mean().sort_values() * 100
    fig, ax = plt.subplots(figsize=(7, 9), dpi=150)
    ax.barh(acc.index, acc.values, color=BLUE, height=0.6)
    for i, v in enumerate(acc.values):
        if i < 3 or i >= len(acc) - 3:
            ax.text(v + 0.3, i, f"{v:.1f}%", va="center", fontsize=8, color=TEXT)
    ax.set_xlim(acc.min() - 5, 100)
    ax.set_xlabel("Accuracy (%), all models and settings", color=MUTED, fontsize=9)
    ax.set_title("Accuracy by language, all 43 languages", loc="left", fontsize=11, color=TEXT)
    style(ax)
    ax.tick_params(axis="y", labelsize=8, colors=TEXT)
    fig.tight_layout()
    fig.savefig(FIG / "accuracy_by_language.png")
    plt.close(fig)


def fig_tokens(df):
    """Output tokens per language relative to English, GPT-5.1 high effort."""
    d = df[(df.model == "GPT-5.1") & (df.effort == "high") & (df.translation == "human")]
    tok = d.groupby("language").output_tokens.mean()
    idx = (tok / tok["English"] * 100).sort_values()
    fig, ax = plt.subplots(figsize=(7, 9), dpi=150)
    colors = [ORANGE if lang == "English" else BLUE for lang in idx.index]
    ax.barh(idx.index, idx.values, color=colors, height=0.6)
    ax.axvline(100, color=MUTED, linewidth=1, linestyle="--")
    for i, v in enumerate(idx.values):
        if i < 3 or i >= len(idx) - 3:
            ax.text(v + 1, i, f"{v:.0f}", va="center", fontsize=8, color=TEXT)
    ax.set_xlabel("Output tokens, English = 100 (GPT-5.1, high effort)", color=MUTED, fontsize=9)
    ax.set_title("The same question costs a different number of tokens per language", loc="left", fontsize=11, color=TEXT)
    style(ax)
    ax.tick_params(axis="y", labelsize=8, colors=TEXT)
    fig.tight_layout()
    fig.savefig(FIG / "tokens_by_language.png")
    plt.close(fig)


def summary(df):
    grid = (
        df.groupby(["model", "effort", "translation"])
        .agg(evaluations=("is_correct", "size"), accuracy=("is_correct", "mean"), avg_output_tokens=("output_tokens", "mean"))
        .reset_index()
    )
    grid["accuracy"] = (grid.accuracy * 100).round(1)
    grid["avg_output_tokens"] = grid.avg_output_tokens.round(0).astype(int)
    grid["effort"] = pd.Categorical(grid.effort, EFFORT_ORDER, ordered=True)
    grid = grid.sort_values(["model", "effort", "translation"])
    wide = grid.pivot_table(index=["model", "effort"], columns="translation", values="accuracy", observed=True).reset_index()
    wide.columns.name = None
    wide = wide.rename(columns={"human": "human translation acc %", "machine": "machine translation acc %"})
    by_cat = (df.groupby("difficulty").is_correct.mean() * 100).round(1)
    text = [
        "# mmPISA-bench evaluation summary",
        "",
        f"Total evaluations: **{len(df):,}** across {df.language.nunique()} languages and {df.qid.nunique()} questions.",
        "",
        "## Accuracy by model, reasoning effort and translation type",
        "",
        wide.to_markdown(index=False),
        "",
        "## Full grid",
        "",
        grid.to_markdown(index=False),
        "",
        "## Accuracy by PISA difficulty level",
        "",
        by_cat.reset_index().rename(columns={"is_correct": "accuracy %"}).to_markdown(index=False),
        "",
    ]
    (OUT / "summary.md").write_text("\n".join(text))
    return wide


if __name__ == "__main__":
    data = load()
    fig_effort(data)
    fig_language(data)
    fig_tokens(data)
    print(summary(data).to_string(index=False))
    print(f"{len(data):,} evaluations")
