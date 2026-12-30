"""Figure 3 — AIHW 3x3 Markov transition matrix paired with pre-escalation pause duration.

Left panel shows within-episode step-to-step transition probabilities on AIHW (30m default) with
episode-level cluster bootstrap 95% confidence intervals (77.6% combined lock-in inside D1/D2).
Right panel shows the pause-before-escalation discovery: jumping from C to D1/D2 follows a significantly
longer pause than steady C -> C fetches across all 6 tested scopes (47.0s vs 4.0s on AIHW).

Usage:
    python3 fig3_aihw_transitions_pause.py results/article4_agent_logs/transition_matrices.csv \
        results/article4_agent_logs/friction_burst_proxy.csv plots/article4_agent_logs/aihw_transitions_and_pause.png
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.colors as mcolors
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
import paths  # noqa: E402
paths.add_to_path(paths.SCRIPTS_SHARED_FIGURES)
from style import setup, plt, INK, INK2, MUTED, COOP, bw, header  # noqa: E402

SOFT_D = "#e09000"
HARD_D = "#d4421a"

trans_csv = Path(sys.argv[1])
burst_csv = Path(sys.argv[2])
out_path = Path(sys.argv[3])
DPI = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--dpi=")), 200))

trans = pd.read_csv(trans_csv)
burst = pd.read_csv(burst_csv)

aihw_t = trans[(trans["scope"] == "AIHW") & (trans["gap_min"] == 30)].copy()
STATES = ["C", "D1", "D2"]
STATE_NAMES = ["Direct\nfetch", "Proxy", "Custom\nscript"]

mat_p = np.zeros((3, 3))
mat_lo = np.zeros((3, 3))
mat_hi = np.zeros((3, 3))
mat_cnt = np.zeros((3, 3), dtype=int)

for i, sf in enumerate(STATES):
    for j, st in enumerate(STATES):
        row = aihw_t[(aihw_t["from_state"] == sf) & (aihw_t["to_state"] == st)].iloc[0]
        # Recompute from counts: the CSV's prob is already rounded to 4 places, and rounding it
        # again for the label gives 47.1% for D2 -> D2 where 174 / 369 = 47.2%.
        mat_p[i, j] = 100.0 * int(row["count"]) / int(row["row_total"])
        mat_lo[i, j] = float(row["ci_lo_95"]) * 100.0
        mat_hi[i, j] = float(row["ci_hi_95"]) * 100.0
        mat_cnt[i, j] = int(row["count"])

b30 = burst[burst["gap_min"] == 30].copy()
SCOPE_ORDER = ["AIHW", "ALL", "UNCTAD", "Thrill Data", "Mapillary", "UNM digital library"]
SCOPE_LABELS = {
    "AIHW": "Australia AIHW",
    "ALL": "All 40 targets",
    "UNCTAD": "UNCTAD",
    "Thrill Data": "Thrill Data",
    "Mapillary": "Mapillary",
    "UNM digital library": "UNM library",
}
b30 = b30.set_index("scope").reindex(SCOPE_ORDER).reset_index()

setup()
W, H = 12.6, 6.7
fig = plt.figure(figsize=(W, H))
topf = header(
    fig,
    0.035,
    "Activity on AIHW tends to stay in workarounds, with longer gaps before escalating",
    "Left shows step-to-step transition probabilities within AIHW bursts of activity (30m cutoff, 95% burst-bootstrap CIs).\n"
    "Right compares median seconds between back-to-back direct fetches and a direct fetch followed by a proxy or script.",
    key=None,
    pad=0.42,
)

BOTTOM = 1.16
PANEL_H = topf - BOTTOM / H

# Left panel: 3x3 transition matrix
ax1 = fig.add_axes([0.095, BOTTOM / H, 0.375, PANEL_H])
bw(ax1, x_grid=False, y_grid=False)

cmap_blue = mcolors.LinearSegmentedColormap.from_list("c_blue", ["#ffffff", "#cfe2f7", "#6ea4e3"])
cmap_warm = mcolors.LinearSegmentedColormap.from_list("d_warm", ["#ffffff", "#fde2d6", "#e57f5c"])

for i in range(3):
    for j in range(3):
        p = mat_p[i, j]
        # Cool tint when moving into C, warm tint when moving into D1/D2
        col = cmap_blue(min(p / 100.0, 0.95)) if j == 0 else cmap_warm(min(p / 90.0, 0.95))
        ax1.add_patch(plt.Rectangle((j - 0.5, i - 0.5), 1.0, 1.0, facecolor=col, edgecolor="#b8b6b0", lw=0.9, zorder=2))
        ax1.text(j, i - 0.14, f"{p:.1f}%", ha="center", va="center", fontsize=12.2, fontweight="bold", color=INK, zorder=4)
        ax1.text(j, i + 0.13, f"[{mat_lo[i, j]:.1f}, {mat_hi[i, j]:.1f}%]", ha="center", va="center", fontsize=8.4, color=INK2, zorder=4)
        ax1.text(j, i + 0.33, f"n = {mat_cnt[i, j]:,}", ha="center", va="center", fontsize=8.2, color=MUTED, zorder=4)

# Highlight box around the 2x2 post-defection lock-in block (rows 1..2, cols 1..2)
ax1.add_patch(plt.Rectangle((0.5, 0.5), 2.0, 2.0, facecolor="none", edgecolor=HARD_D, lw=2.0, ls=(0, (4, 2)), zorder=5))

ax1.set_xlim(-0.5, 2.5)
ax1.set_ylim(2.5, -0.5)
ax1.set_xticks([0, 1, 2])
ax1.set_xticklabels(STATE_NAMES, fontsize=9.6)
ax1.set_yticks([0, 1, 2])
ax1.set_yticklabels(STATE_NAMES, fontsize=9.6)
ax1.set_xlabel("Next scan state (t + 1)", fontsize=10.6, color=INK2, labelpad=7)
ax1.set_ylabel("Current scan state (t)", fontsize=10.6, color=INK2, labelpad=6)
ax1.set_title("AIHW within-burst transitions (77.6% stay in proxy or script)", fontsize=11.3, fontweight="bold", color=INK, pad=10)

# Right panel: Dumbbell chart of median pause (C -> C vs C -> D)
ax2 = fig.add_axes([0.605, BOTTOM / H, 0.36, PANEL_H])
bw(ax2, x_grid=True, y_grid=False)

ys = np.arange(len(b30))
ax2.axhspan(-0.45, 0.45, facecolor="#f2f7fd", edgecolor="none", zorder=0.5)

for idx, row in b30.iterrows():
    g_cc = float(row["median_gap_C_to_C_sec"])
    g_cd = float(row["median_gap_C_to_D_sec"])
    ratio = g_cd / g_cc if g_cc > 0 else 0.0

    ax2.annotate(
        "",
        xy=(g_cd - 2.0, idx),
        xytext=(g_cc + 1.5, idx),
        arrowprops=dict(arrowstyle="-|>,head_length=0.48,head_width=0.26", color="#8c8a84", lw=1.6),
        zorder=2.5,
    )
    ax2.scatter([g_cc], [idx], s=68, marker="o", facecolor=COOP, edgecolor=INK, linewidths=0.8, zorder=4)
    ax2.scatter([g_cd], [idx], s=68, marker="s", facecolor=HARD_D, edgecolor=INK, linewidths=0.8, zorder=4.5)

    ax2.text(
        g_cd + 3.2,
        idx,
        f"{g_cd:.1f}s ({ratio:.1f}x)",
        va="center",
        ha="left",
        fontsize=9.2,
        fontweight="bold" if row["scope"] == "AIHW" else "normal",
        color=INK if row["scope"] == "AIHW" else INK2,
    )

# Legend inside right panel bottom-right open area
ax2.scatter([92], [1.15], s=62, marker="o", facecolor=COOP, edgecolor=INK, linewidths=0.8, zorder=5)
ax2.text(98.5, 1.15, "Direct to direct gap", fontsize=9.1, color=INK2, va="center")
ax2.scatter([92], [1.65], s=62, marker="s", facecolor=HARD_D, edgecolor=INK, linewidths=0.8, zorder=5)
ax2.text(98.5, 1.65, "Direct to proxy/script gap", fontsize=9.1, color=INK2, va="center")

ax2.set_xlim(-4, 206)
ax2.set_ylim(len(b30) - 0.45, -0.55)
ax2.set_yticks(ys)
ax2.set_yticklabels([SCOPE_LABELS[s] for s in b30["scope"]], fontsize=9.8)
for tick_lbl, s in zip(ax2.get_yticklabels(), b30["scope"]):
    if s == "AIHW":
        tick_lbl.set_fontweight("bold")
        tick_lbl.set_color(INK)
ax2.set_xlabel("Median pause before next scan (seconds)", fontsize=10.6, color=INK2, labelpad=7)
ax2.set_title("Longer pause before escalating (all p <= 0.0013)", fontsize=11.3, fontweight="bold", color=INK, pad=10)

fig.text(
    0.035,
    0.15 / H,
    "Dashed red box marks transitions staying in proxy or script (1,435 of 1,849 steps = 77.6%). Back-to-back scans may come from different senders, so these describe the activity, not single agents.",
    fontsize=8.8,
    color=MUTED,
    va="bottom",
)

out_path.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(out_path, dpi=DPI)
print("ok", out_path)
