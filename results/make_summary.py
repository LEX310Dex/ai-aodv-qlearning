"""Summarise AI-AODV vs default AODV from results/measurements.csv.

Values are transcribed from the per-scenario comparison charts. Throughput is total kilobits
received (the AWK script's "Throughput (kbps)" counter) in millions; the charts' throughput
labels lost the exponent of awk's scientific notation (e.g. 1.0094e+07 -> "1.0094"), so it is
restored here. Delay is the AWK script's average end-to-end delay counter.

Improvement % is positive when AI-AODV is better: lower route errors, routing overhead and
delay, or higher throughput. Usage: python results/make_summary.py
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
df = pd.read_csv(ROOT / "measurements.csv")
LOWER_BETTER = {"route_errors": "Route errors (RERR)", "routing_overhead": "Routing overhead", "delay": "End-to-end delay"}
HIGHER_BETTER = {"throughput_mkbit": "Throughput"}

rows = []
for (scen, mins, run), g in df.groupby(["scenario", "sim_min", "run"], sort=False):
    a, b = g[g.protocol == "AODV"].iloc[0], g[g.protocol == "AI-AODV"].iloc[0]
    r = {"scenario": scen, "sim_min": mins, "run": run, "nodes": a.nodes}
    for k in LOWER_BETTER:
        r[k] = round(100 * (a[k] - b[k]) / a[k], 1)
    for k in HIGHER_BETTER:
        r[k] = round(100 * (b[k] - a[k]) / a[k], 1)
    rows.append(r)
imp = pd.DataFrame(rows)
imp.to_csv(ROOT / "improvement.csv", index=False)

# headline: longest simulation per scenario (mean over its runs)
longest = imp[imp.sim_min == imp.groupby("scenario").sim_min.transform("max")]
head = longest.groupby("scenario", sort=False)[list(LOWER_BETTER) + list(HIGHER_BETTER)].mean().round(1)
head.insert(0, "runs", longest.groupby("scenario", sort=False).size())
head.insert(0, "minutes", longest.groupby("scenario", sort=False).sim_min.first())
print(head.to_string())

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

bg, fg, muted, grid = "#0f172a", "#e2e8f0", "#94a3b8", "#1e293b"
colors = ["#64748b", "#38bdf8", "#a3e635", "#fbbf24"]
metrics = {**LOWER_BETTER, **HIGHER_BETTER}
fig, ax = plt.subplots(figsize=(13, 5.6), facecolor=bg)
x = np.arange(len(metrics)); w = 0.2
for i, (scen, row) in enumerate(head.iterrows()):
    vals = [row[k] for k in metrics]
    bars = ax.bar(x + (i - 1.5) * w, vals, w, color=colors[i], label=f"{scen}  ({int(row.minutes)} min)")
    for bar, v in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width() / 2, v + (1.5 if v >= 0 else -1.5), f"{v:+.0f}%",
                ha="center", va="bottom" if v >= 0 else "top", color=fg, fontsize=8.5)
ax.axhline(0, color=muted, lw=1)
ax.set_xticks(x, list(metrics.values()), color=fg, fontsize=11)
ax.set_ylabel("AI-AODV improvement over AODV (%)", color=fg)
ax.tick_params(colors=muted); ax.set_facecolor(bg); ax.grid(axis="y", color=grid); ax.set_axisbelow(True)
for s in ax.spines.values(): s.set_visible(False)
ax.legend(frameon=False, labelcolor=fg, fontsize=9, loc="upper right", ncol=1)
ax.set_ylim(-68, 75)
ax.set_title("Q-learning AODV vs default AODV in ns-2 · longest simulation per topology · above 0 = AI better",
             color=fg, fontsize=12.5, loc="left", pad=12)
fig.tight_layout()
fig.savefig(ROOT / "summary.png", dpi=150, facecolor=bg)
print("saved results/summary.png")
