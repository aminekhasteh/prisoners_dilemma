"""Figure 2 — Inter-request time-gap distribution across AIHW and all 40 targets.

Shows why 30 minutes sits cleanly in the quiet valley past the active burst peak (77.5% of AIHW
gaps <= 60s, 98.8% <= 15m, and only 0.5% > 30m), with vertical markers for 15m, 30m, and 60m.

Usage:
    python3 fig2_gap_elbow.py results/article4_agent_logs/gap_distribution.csv \
        plots/article4_agent_logs/gap_elbow_distribution.png
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
import paths  # noqa: E402
paths.add_to_path(paths.SCRIPTS_SHARED_FIGURES)
from style import setup, plt, INK, INK2, MUTED, COOP, bw, header  # noqa: E402

in_csv = Path(sys.argv[1])
out_path = Path(sys.argv[2])
DPI = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--dpi=")), 200))

df = pd.read_csv(in_csv)

BIN_ORDER = [
    "0s",
    "(0,1]s",
    "(1,5]s",
    "(5,15]s",
    "(15,60]s",
    "(60,300]s",
    "(300,900]s",
    "(900,1800]s",
    "(1800,3600]s",
    "(3600,14400]s",
    "(14400,86400]s",
    ">86400s",
]
BIN_LABELS = [
    "0s\n(same sec)",
    "0–1s",
    "1–5s",
    "5–15s",
    "15–60s",
    "1–5m",
    "5–15m",
    "15–30m",
    "30–60m",
    "1–4h",
    "4–24h",
    ">24h",
]

aihw = df[df["scope"] == "AIHW"].set_index("bin").reindex(BIN_ORDER)
all_t = df[df["scope"] == "ALL"].set_index("bin").reindex(BIN_ORDER)

setup()
W, H = 11.4, 6.4
fig = plt.figure(figsize=(W, H))
topf = header(
    fig,
    0.04,
    "Almost all consecutive scans fire within minutes, leaving a clear 30-minute elbow",
    "Share of consecutive within-target time gaps falling in each log-spaced interval across Australia's AIHW (4,843 gaps)\n"
    "and all 40 targets combined (37,609 gaps). Gaps past the cutoff start a new lower-bound episode.",
    key=None,
    pad=0.46,
)

leg_ax = fig.add_axes([0.04, topf + 0.08 / H, 0.90, 0.28 / H])
leg_ax.set_xlim(0, 100)
leg_ax.set_ylim(0, 1)
leg_ax.axis("off")
leg_ax.add_patch(plt.Rectangle((0.2, 0.22), 2.2, 0.56, facecolor=COOP, alpha=0.90, edgecolor=INK, lw=0.7))
leg_ax.text(3.1, 0.5, "Australia AIHW (4,843 gaps, median 5s)", fontsize=9.8, color=INK2, va="center")
leg_ax.add_patch(plt.Rectangle((36.5, 0.22), 2.2, 0.56, facecolor="#cbc9c2", edgecolor="#6e6d68", lw=0.7))
leg_ax.text(39.4, 0.5, "All 40 targets combined (37,609 gaps, median 10s)", fontsize=9.8, color=INK2, va="center")

LEFT, RIGHT, BOTTOM = 0.88, 0.35, 1.02
ax = fig.add_axes([LEFT / W, BOTTOM / H, 1 - (LEFT + RIGHT) / W, topf - BOTTOM / H])
bw(ax, x_grid=False, y_grid=True)

xs = np.arange(len(BIN_ORDER))
w = 0.36

# Shaded quiet-gap zone (> 30m corresponds to bins 8..11, boundary at x = 7.5)
ax.axvspan(7.5, 11.6, facecolor="#faf4ef", edgecolor="none", zorder=0.5)

bars_all = ax.bar(xs - w / 2, all_t["pct"].to_numpy(), width=w, color="#cbc9c2", edgecolor="#6e6d68", lw=0.7, zorder=2.5)
bars_aihw = ax.bar(xs + w / 2, aihw["pct"].to_numpy(), width=w, color=COOP, alpha=0.90, edgecolor=INK, lw=0.7, zorder=3)

# Cutoff markers between bins: 15m = 6.5, 30m = 7.5, 60m = 8.5
cutoffs = [
    (6.5, "15m cutoff\n(59 AIHW eps)", "#6b6a66", (0, (3, 2.5)), 1.1, 29.5),
    (7.5, "30m default\n(24 AIHW eps)", "#c83e12", "-", 1.7, 23.0),
    (8.5, "60m cutoff\n(12 AIHW eps)", "#6b6a66", (0, (3, 2.5)), 1.1, 16.5),
]
for cx, ctxt, col, ls, lw_c, ty in cutoffs:
    ax.axvline(cx, color=col, ls=ls, lw=lw_c, zorder=4)
    ax.text(
        cx + 0.14,
        ty,
        ctxt,
        fontsize=8.9,
        fontweight="bold" if "30m" in ctxt else "normal",
        color=col if "30m" in ctxt else INK2,
        va="center",
        ha="left",
        bbox=dict(boxstyle="round,pad=0.22", facecolor="white", edgecolor="none", alpha=0.88),
        zorder=5,
    )

# Direct callouts on burst peak and quiet tail
ax.annotate(
    "34.0% of AIHW scans arrive\n1 to 5 seconds apart (77.5% <= 60s)",
    xy=(2 + w / 2, float(aihw.loc["(1,5]s", "pct"])),
    xytext=(3.25, 34.3),
    fontsize=9.3,
    fontweight="bold",
    color=INK,
    va="center",
    ha="left",
    arrowprops=dict(arrowstyle="-|>,head_length=0.45,head_width=0.25", color=INK, lw=0.95, connectionstyle="arc3,rad=-0.12"),
    zorder=6,
)

ax.text(
    9.65,
    8.2,
    "New-episode zone (>30m)\nOnly 0.5% of AIHW gaps\nand 2.2% of all gaps",
    fontsize=9.0,
    color="#8f3415",
    ha="center",
    va="center",
    bbox=dict(boxstyle="round,pad=0.35", facecolor="white", edgecolor="#e3bfb0", lw=0.8),
    zorder=5,
)

ax.set_xlim(-0.6, 11.6)
ax.set_ylim(0, 38.5)
ax.set_xticks(xs)
ax.set_xticklabels(BIN_LABELS, fontsize=9.3)
ax.set_ylabel("Share of consecutive within-target gaps (%)", fontsize=10.8, color=INK2)

fig.text(
    0.04,
    0.16 / H,
    "Computed across all 37,649 included reports sorted chronologically within each of the 40 target data sources.",
    fontsize=8.9,
    color=MUTED,
    va="bottom",
)

out_path.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(out_path, dpi=DPI)
print("ok", out_path)
