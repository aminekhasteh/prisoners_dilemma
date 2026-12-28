"""Figure 5 — Idle-gap sensitivity check across 15-minute, 30-minute, and 60-minute cutoffs.

Left panel shows step-level Markov persistence P(C -> C) and post-defection lock-in P(stay D1/D2)
remain virtually invariant across all three cutoffs for both AIHW and all 40 targets combined.
Right panel shows how merging nearby bursts alters episode-level opening niceness and ever-escalated
rates transparently across 15m (59 AIHW eps), 30m (24 eps), and 60m (12 eps).

Usage:
    python3 fig5_gap_sensitivity.py results/article4_agent_logs/sensitivity_by_gap.csv \
        results/article4_agent_logs/transition_matrices.csv plots/article4_agent_logs/idle_gap_sensitivity.png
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

HARD_D = "#d4421a"
SOFT_D = "#e09000"

sens_csv = Path(sys.argv[1])
trans_csv = Path(sys.argv[2])
out_path = Path(sys.argv[3])
DPI = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--dpi=")), 200))

sens = pd.read_csv(sens_csv)
trans = pd.read_csv(trans_csv)

GAPS = [15, 30, 60]
SETTINGS = [f"{g}m_all_included" for g in GAPS]

aihw_s = sens[(sens["scope"] == "AIHW") & (sens["setting"].isin(SETTINGS))].set_index("setting").reindex(SETTINGS)
all_s = sens[(sens["scope"] == "ALL") & (sens["setting"].isin(SETTINGS))].set_index("setting").reindex(SETTINGS)


def get_cc_ci(scope: str) -> tuple[np.ndarray, np.ndarray]:
    lo, hi = [], []
    for g in GAPS:
        r = trans[(trans["scope"] == scope) & (trans["gap_min"] == g) & (trans["from_state"] == "C") & (trans["to_state"] == "C")].iloc[0]
        lo.append(float(r["ci_lo_95"]) * 100.0)
        hi.append(float(r["ci_hi_95"]) * 100.0)
    return np.array(lo), np.array(hi)


setup()
W, H = 12.2, 6.45
fig = plt.figure(figsize=(W, H))
topf = header(
    fig,
    0.04,
    "Step-level persistence and lock-in barely move across 15m, 30m, and 60m cutoffs",
    "Sensitivity check comparing Australia's AIHW (solid lines) against all 40 targets combined (dashed lines) as the quiet-gap\n"
    "burst boundary doubles from 15 minutes to 30 minutes (default) and 60 minutes.",
    [("line", COOP, "Cooperative persistence / start C"), ("line", HARD_D, "Post-defection lock-in / ever escalated"), ("tft", "#6b6a66", "All 40 targets (dashed)")],
    pad=0.54,
)

BOTTOM = 1.02
PANEL_H = topf - BOTTOM / H
ax1 = fig.add_axes([0.075, BOTTOM / H, 0.40, PANEL_H])
ax2 = fig.add_axes([0.565, BOTTOM / H, 0.395, PANEL_H])
bw(ax1, x_grid=True, y_grid=True)
bw(ax2, x_grid=True, y_grid=True)

xs = np.array([0, 1, 2])

# Highlight default 30m column
for ax in (ax1, ax2):
    ax.axvspan(0.84, 1.16, facecolor="#f5f4ef", edgecolor="none", zorder=0.5)

# Left panel: Step-level rates (virtually flat!)
aihw_cc = aihw_s["p_C_to_C"].to_numpy(dtype=float) * 100.0
all_cc = all_s["p_C_to_C"].to_numpy(dtype=float) * 100.0
aihw_lock = aihw_s["lock_in_rate_step_pct"].to_numpy(dtype=float)
all_lock = all_s["lock_in_rate_step_pct"].to_numpy(dtype=float)

aihw_cc_lo, aihw_cc_hi = get_cc_ci("AIHW")
ax1.fill_between(xs, aihw_cc_lo, aihw_cc_hi, color=COOP, alpha=0.13, zorder=1.5)

ax1.plot(xs, all_cc, color=COOP, ls=(0, (5, 3)), lw=1.8, marker="o", ms=6, mfc="white", mec=COOP, mew=1.5, zorder=3)
ax1.plot(xs, aihw_cc, color=COOP, ls="-", lw=2.3, marker="o", ms=7, mfc=COOP, mec=INK, mew=0.7, zorder=4)

ax1.plot(xs, all_lock, color=HARD_D, ls=(0, (5, 3)), lw=1.8, marker="s", ms=6, mfc="white", mec=HARD_D, mew=1.5, zorder=3)
ax1.plot(xs, aihw_lock, color=HARD_D, ls="-", lw=2.3, marker="s", ms=7, mfc=HARD_D, mec=INK, mew=0.7, zorder=4)

ax1.text(1.0, all_cc[1] + 2.2, f"All targets P(C to C) {all_cc[1]:.1f}%", ha="center", va="bottom", fontsize=8.9, color=INK2)
ax1.text(0.45, aihw_cc[1] - 2.2, f"AIHW P(C to C) {aihw_cc[1]:.1f}%", ha="center", va="top", fontsize=9.1, fontweight="bold", color=COOP)
ax1.text(1.52, aihw_lock[1] + 1.9, f"AIHW lock-in {aihw_lock[1]:.1f}%", ha="center", va="bottom", fontsize=9.1, fontweight="bold", color=HARD_D)
ax1.text(1.0, all_lock[1] - 2.6, f"All targets lock-in {all_lock[1]:.1f}%", ha="center", va="top", fontsize=8.9, color=INK2)

ax1.set_xlim(-0.25, 2.25)
ax1.set_ylim(50, 100)
ax1.set_xticks(xs)
ax1.set_xticklabels(["15m gap", "30m default", "60m gap"], fontsize=10.0)
ax1.set_ylabel("Step-to-step transition probability (%)", fontsize=10.6, color=INK2)
ax1.set_title("Step-level Markov rates (invariant)", fontsize=11.3, fontweight="bold", color=INK, pad=9)

# Right panel: Episode-level metrics
aihw_sc = aihw_s["pct_start_C"].to_numpy(dtype=float)
all_sc = all_s["pct_start_C"].to_numpy(dtype=float)
aihw_esc = aihw_s["pct_ever_escalated"].to_numpy(dtype=float)
all_esc = all_s["pct_ever_escalated"].to_numpy(dtype=float)

ax2.plot(xs, all_sc, color=COOP, ls=(0, (5, 3)), lw=1.8, marker="o", ms=6, mfc="white", mec=COOP, mew=1.5, zorder=3)
ax2.plot(xs, aihw_sc, color=COOP, ls="-", lw=2.3, marker="o", ms=7, mfc=COOP, mec=INK, mew=0.7, zorder=4)

ax2.plot(xs, all_esc, color=HARD_D, ls=(0, (5, 3)), lw=1.8, marker="D", ms=6, mfc="white", mec=HARD_D, mew=1.5, zorder=3)
ax2.plot(xs, aihw_esc, color=HARD_D, ls="-", lw=2.3, marker="D", ms=7, mfc=HARD_D, mec=INK, mew=0.7, zorder=4)

# Clean non-overlapping labels on right panel
ep_nums = list(aihw_s["n_episodes"].astype(int))
ax2.text(0.0, aihw_esc[0] - 3.4, f"{aihw_esc[0]:.1f}%\n(n={ep_nums[0]})", ha="center", va="top", fontsize=8.4, color=HARD_D)
ax2.text(1.0, aihw_esc[1] - 3.6, f"{aihw_esc[1]:.1f}% (n={ep_nums[1]})", ha="center", va="top", fontsize=8.7, fontweight="bold", color=HARD_D,
         bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none", alpha=0.88), zorder=5)
ax2.text(2.0, aihw_esc[2] - 3.4, f"{aihw_esc[2]:.1f}%\n(n={ep_nums[2]})", ha="center", va="top", fontsize=8.4, color=HARD_D)

ax2.text(1.0, all_sc[1] + 2.4, f"All targets start C ({all_sc[1]:.1f}% at 30m)", ha="center", va="bottom", fontsize=8.8, color=INK2)
ax2.text(1.0, aihw_sc[1] - 3.6, f"AIHW start C ({aihw_sc[1]:.1f}% at 30m)", ha="center", va="top", fontsize=8.9, fontweight="bold", color=COOP)
ax2.text(2.0, aihw_sc[2] + 2.4, f"{aihw_sc[2]:.1f}%", ha="center", va="bottom", fontsize=8.4, fontweight="bold", color=COOP)
ax2.text(1.0, all_esc[1] - 3.8, f"All targets ever escalate ({all_esc[1]:.1f}% at 30m)", ha="center", va="top", fontsize=8.8, color=INK2)

ax2.set_xlim(-0.28, 2.28)
ax2.set_ylim(20, 100)
ax2.set_xticks(xs)
ax2.set_xticklabels(["15m gap\n(1,280 bursts)", "30m default\n(884 bursts)", "60m gap\n(666 bursts)"], fontsize=9.8)
ax2.set_ylabel("Share of bursts (%)", fontsize=10.6, color=INK2)
ax2.set_title("Burst-level rates across gap cutoffs", fontsize=11.3, fontweight="bold", color=INK, pad=9)

fig.text(
    0.04,
    0.13 / H,
    "Shaded blue band on left shows the 95% burst-bootstrap CI for AIHW P(C to C). Across all three cutoffs, AIHW lock-in stays between 77.6% and 77.7%.",
    fontsize=8.8,
    color=MUTED,
    va="bottom",
)

out_path.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(out_path, dpi=DPI)
print("ok", out_path)
