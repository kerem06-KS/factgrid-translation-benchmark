"""Draw the write-up charts from results/*.csv (no data/ access needed).

Writes a light and a dark SVG of each chart to results/figures/:
  scores_by_model   chrF++ per model, 2x2 (direction x text type), bars from 0
  speed_memory      seconds per sentence and peak memory, open models only

Colour has one job: Google vs open models.
Every mark carries its model name, so identity never depends on colour.

Usage:
    .venv/bin/python src/make_charts.py [--preview DIR]   # DIR: also write PNGs
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
OUT = RESULTS / "figures"

# GitHub page backgrounds; series colours checked for colour-blind separation
# and contrast against each background (dataviz validator, all pairs).
THEMES = {
    "light": dict(bg="#ffffff", ink="#1f2328", ink2="#59636e", grid="#e7e7e7",
                  axis="#c2c2c2", cloud="#257de0", local="#f47230"),
    "dark": dict(bg="#0d1117", ink="#e6edf3", ink2="#9198a1", grid="#262c36",
                 axis="#3d444d", cloud="#338ced", local="#e76624"),
}
NAMES = {
    "google_cloud": "Google",
    "madlad400_3b": "MADLAD-400 3B",
    "helsinki_tc_big": "Helsinki tc-big",
    "helsinki_tc_big_en_tr": "Helsinki tc-big",
    "nllb_600m": "NLLB-200 600M",
    "helsinki_tr_en": "Helsinki opus-mt-tr-en",
}
SETS = [("general", "General text (FLORES-200)"), ("archaeology", "Archaeology text (AKT 6e)")]
DIRS = [("tr-en", "Turkish → English"), ("en-tr", "English → Turkish")]

plt.rcParams.update({
    "font.family": "DejaVu Sans",  # bundled with matplotlib: same output everywhere
    "font.size": 10,
    "svg.hashsalt": "factgrid",
    "svg.fonttype": "path",
})


def colour(t: dict, model: str) -> str:
    return t["cloud"] if model == "google_cloud" else t["local"]


def style_axis(ax, t: dict, grid_axis: str) -> None:
    ax.set_facecolor(t["bg"])
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(t["axis"])
    ax.tick_params(colors=t["ink2"], length=0, labelsize=9)
    ax.grid(axis=grid_axis, color=t["grid"], linewidth=0.8)
    ax.set_axisbelow(True)


def legend(fig, t: dict, y: float) -> None:
    handles = [Patch(color=t["cloud"], label="Google"), Patch(color=t["local"], label="Open models")]
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, y), ncol=2,
               frameon=False, labelcolor=t["ink2"], fontsize=9.5, handlelength=1.2,
               columnspacing=2.0)


def title(fig, t: dict, text: str, *subs: str) -> None:
    """Title and subtitle lines at fixed point offsets from the top edge."""
    h = fig.get_figheight() * 72  # figure height in points
    fig.text(0.02, 1 - 14 / h, text, ha="left", va="top", fontsize=13, weight="bold",
             color=t["ink"])
    for k, sub in enumerate(subs):
        fig.text(0.02, 1 - (40 + 18 * k) / h, sub, ha="left", va="top", fontsize=9.5,
                 color=t["ink2"])


def panel_heading(ax, t: dict, direction: str, line: str, column: str | None = None,
                  bold_line: bool = False) -> None:
    """Stacked headings above a panel, spaced in points so they never touch:
    text type (top row only), direction, then the verdict or explanation line."""
    kw = dict(xy=(0, 1), xycoords="axes fraction", textcoords="offset points",
              ha="left", va="bottom")
    ax.annotate(line, xytext=(0, 9), fontsize=9.5, color=t["ink"] if bold_line else t["ink2"],
                weight="bold" if bold_line else "normal", **kw)
    ax.annotate(direction, xytext=(0, 30), fontsize=10.5, weight="bold", color=t["ink"], **kw)
    if column:
        ax.annotate(column, xytext=(0, 58), fontsize=12, weight="bold", color=t["ink"], **kw)


def verdict_line(panel: pd.DataFrame) -> tuple[str, list[str]]:
    """Panel subtitle in words, plus the models tied with the top."""
    win = panel[panel["verdict"] == "winner"]
    if len(win):
        return f"Winner: {NAMES[win.iloc[0]['model']]}", []
    tied = panel[panel["verdict"] == "too close to call with top"]["model"].tolist()
    n = {1: "two", 2: "three", 3: "four"}[len(tied)]
    return f"No clear winner: top {n} too close to call", tied


def scores_by_model(scores: pd.DataFrame, t: dict) -> plt.Figure:
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.6), sharex=True,
                             gridspec_kw=dict(height_ratios=[5, 4], hspace=0.7, wspace=0.62))
    fig.patch.set_facecolor(t["bg"])
    for i, (d, dlabel) in enumerate(DIRS):
        for j, (s, slabel) in enumerate(SETS):
            ax = axes[i, j]
            p = scores[(scores["set"] == s) & (scores["direction"] == d)]
            p = p.sort_values("chrfpp", ascending=True)
            line, tied = verdict_line(p)
            y = range(len(p))
            ax.barh(list(y), p["chrfpp"], height=0.62,
                    color=[colour(t, m) for m in p["model"]])
            top = p["chrfpp"].max()
            for k, (_, r) in enumerate(p.iterrows()):
                label = f"{r['chrfpp']:.1f}"
                if r["model"] in tied:
                    label += "  tie"
                ax.text(r["chrfpp"] + 1.2, k, label, va="center", fontsize=9, color=t["ink"],
                        weight="bold" if r["chrfpp"] == top else "normal")
            ax.set_yticks(list(y), [NAMES[m] for m in p["model"]], color=t["ink"])
            ax.set_xlim(0, 100)
            ax.set_xticks(range(0, 101, 20))
            style_axis(ax, t, "x")
            panel_heading(ax, t, dlabel, line, slabel if i == 0 else None, bold_line=True)
    for ax in axes[1]:
        ax.set_xlabel("Match with human translation (chrF++, higher is better)",
                      color=t["ink2"], fontsize=9)
    title(fig, t, "Translation quality by model",
          "A model wins only if its lead is too large to be chance (95% confidence). "
          "Otherwise the top two are a tie.")
    legend(fig, t, 0.905)
    fig.subplots_adjust(left=0.165, right=0.98, top=0.72, bottom=0.08)
    return fig


def speed_memory(speed: pd.DataFrame, t: dict) -> plt.Figure:
    tr = speed[speed["direction"] == "tr-en"].sort_values("seconds_per_sentence_median")
    en = speed[speed["direction"] == "en-tr"].sort_values("seconds_per_sentence_median")
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.9), sharey=True,
                             gridspec_kw=dict(wspace=0.25))
    fig.patch.set_facecolor(t["bg"])
    y = list(range(len(tr)))[::-1]  # fastest at the top
    panels = [
        ("seconds_per_sentence_median", "Seconds per sentence", "Lower is faster",
         lambda v: f"{v:.2f} s", 5),
        ("peak_memory_gb_median", "Peak memory", "Lower needs a smaller machine",
         lambda v: f"{v:.1f} GB", 12),
    ]
    for ax, (col, head, line, fmt, xmax) in zip(axes, panels):
        ax.barh(y, tr[col], height=0.58, color=t["local"])
        for yy, v in zip(y, tr[col]):
            ax.text(v + xmax * 0.015, yy, fmt(v), va="center", fontsize=9.5, color=t["ink"])
        ax.set_xlim(0, xmax)
        style_axis(ax, t, "x")
        panel_heading(ax, t, head, line)
    axes[0].set_yticks(y, [NAMES[m] for m in tr["model"]], color=t["ink2"])
    axes[0].set_xlabel("Seconds per sentence", color=t["ink2"], fontsize=9)
    axes[1].set_xlabel("GB, whole process at its peak", color=t["ink2"], fontsize=9)
    title(fig, t, "Speed and memory",
          "Open models, Turkish → English, Apple M3 with 16 GB. "
          "Timed on 50 sentences translated fresh, three times; middle result shown.",
          "Google is left out because its speed can't be compared fairly.")
    note = ", ".join(f"{NAMES[m]} {v:.2f} s" for m, v in
                     zip(en["model"], en["seconds_per_sentence_median"]))
    fig.text(0.02, 0.03, f"English → Turkish: {note}; memory is the same. "
             "Helsinki opus-mt-tr-en only translates Turkish → English.",
             ha="left", va="bottom", fontsize=9, color=t["ink2"])
    fig.subplots_adjust(left=0.165, right=0.98, top=0.62, bottom=0.22)
    return fig


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--preview", type=Path, help="also write PNG previews to this folder")
    args = ap.parse_args()

    scores = pd.read_csv(RESULTS / "scores.csv")
    speed = pd.read_csv(RESULTS / "speed_memory.csv")
    OUT.mkdir(exist_ok=True)
    charts = {
        "scores_by_model": lambda t: scores_by_model(scores, t),
        "speed_memory": lambda t: speed_memory(speed, t),
    }
    for name, draw in charts.items():
        for mode, t in THEMES.items():
            fig = draw(t)
            path = OUT / f"{name}_{mode}.svg"
            fig.savefig(path, format="svg", facecolor=t["bg"], metadata={"Date": None})
            if args.preview:
                args.preview.mkdir(parents=True, exist_ok=True)
                fig.savefig(args.preview / f"{name}_{mode}.png", dpi=110, facecolor=t["bg"])
            plt.close(fig)
            print(f"Wrote {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
