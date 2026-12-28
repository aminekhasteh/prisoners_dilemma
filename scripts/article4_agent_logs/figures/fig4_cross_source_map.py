"""Figure 4 — Cross-source escalation and lock-in map across the top 14 targets + Boomlify.

Mirrors Article 3's two-panel niceness-and-persistence layout:
  - Left panel: Episode opening niceness (% starting in C) paired with % of episodes that ever escalate (D1/D2)
    and % deploying custom scripts (D2).
  - Right panel: Step-level post-defection lock-in P(stay in D1/D2 | currently in D1/D2) for sources with
    at least 10 post-defection transitions.

Usage:
    python3 fig4_cross_source_map.py results/article4_agent_logs/source_escalation_metrics.csv \
        plots/article4_agent_logs/cross_source_escalation_map.png
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
import paths  # noqa: E402
paths.add_to_path(paths.SCRIPTS_SHARED_FIGURES)
from style import setup, plt, INK, INK2, MUTED, LINE, COOP, bw, header  # noqa: E402

SOFT_D = "#e09000"
HARD_D = "#d4421a"

in_csv = Path(sys.argv[1])
out_path = Path(sys.argv[2])
DPI = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--dpi=")), 200))

df = pd.read_csv(in_csv)

# All named targets with >= 200 scans (excluding 'Source not identified') plus Boomlify as 100%-D2 benchmark
keep = df[(df["n_events"] >= 200) & (df["data_source"] != "Source not identified")].copy()
boom = df[df["data_source"] == "Boomlify"].copy()
sub = pd.concat([keep, boom], ignore_index=True)
# Sort by % of episodes ever escalating descending so escalation ladder reads cleanly top-to-bottom
sub = sub.sort_values(["pct_ever_escalated", "n_events"], ascending=[False, False]).reset_index(drop=True)

setup()
W, H = 13.0, 8.0
fig = plt.figure(figsize=(W, H))
topf = header(
    fig,
    0.03,
    "Most targets start with cooperative fetches, yet stay locked in once escalated",
    "Comparison across all 14 named targets with at least 200 scans plus Boomlify (disposable-email signup tool), using 30-minute bursts of activity.\n"
    "Left tracks opening niceness and burst escalation; right shows step-level lock-in once a burst enters D1 or D2.",
    key=None,
    pad=0.72,
)

# Clean legend row well above panel titles
leg_ax = fig.add_axes([0.03, topf + 0.34 / H, 0.94, 0.28 / H])
leg_ax.set_xlim(0, 100)
leg_ax.set_ylim(0, 1)
leg_ax.axis("off")
for lx, mk, col, txt in [
    (0.8, "o", COOP, "Bursts starting in C (opening niceness)"),
    (31.0, "D", SOFT_D, "Bursts ever escalating (D1 or D2)"),
    (59.0, "s", HARD_D, "Bursts with custom scripts (D2)"),
    (84.5, "s", "#7a2613", "Step lock-in P(stay D)"),
]:
    leg_ax.scatter([lx], [0.5], s=56, marker=mk, facecolor=col, edgecolor=INK, linewidths=0.7, clip_on=False)
    leg_ax.text(lx + 1.35, 0.5, txt, fontsize=9.3, color=INK2, va="center", ha="left")

LEFT, RIGHT, BOTTOM = 2.65, 0.40, 1.04
PANEL_H = topf - BOTTOM / H
ax1 = fig.add_axes([LEFT / W, BOTTOM / H, 0.42, PANEL_H])
ax2 = fig.add_axes([LEFT / W + 0.455, BOTTOM / H, 0.30, PANEL_H])
bw(ax1, x_grid=True, y_grid=False)
bw(ax2, x_grid=True, y_grid=False)

ys = np.arange(len(sub))

for idx, row in sub.iterrows():
    is_aihw = row["data_source"] == "AIHW"
    if is_aihw:
        ax1.axhspan(idx - 0.44, idx + 0.44, facecolor="#fdf2ee", edgecolor="none", zorder=0.5)
        ax2.axhspan(idx - 0.44, idx + 0.44, facecolor="#fdf2ee", edgecolor="none", zorder=0.5)

    p_c = float(row["pct_start_C"])
    p_esc = float(row["pct_ever_escalated"])
    p_d2 = float(row["pct_ever_D2"])

    # Left panel: horizontal guide + 3 markers (nudge D1/D2 vertically by +-0.10 when tied so both remain visible)
    lo_x = min(p_c, p_esc, p_d2)
    hi_x = max(p_c, p_esc, p_d2)
    ax1.plot([lo_x, hi_x], [idx, idx], color=LINE, lw=1.2, zorder=2)
    dy_tie = 0.11 if abs(p_esc - p_d2) < 1.2 else 0.0
    ax1.scatter([p_d2], [idx + dy_tie], s=52, marker="s", facecolor=HARD_D, edgecolor=INK, linewidths=0.7, zorder=4.2)
    ax1.scatter([p_esc], [idx - dy_tie], s=54, marker="D", facecolor=SOFT_D, edgecolor=INK, linewidths=0.7, zorder=4.4)
    ax1.scatter([p_c], [idx], s=58, marker="o", facecolor=COOP, edgecolor=INK, linewidths=0.7, zorder=4.6)

    # Row label on left of ax1
    src_name = str(row["data_source"])
    sub_lbl = f"{int(row['n_events']):,} scans, {int(row['n_episodes'])} bursts"
    ax1.text(
        -3.5,
        idx - 0.11,
        src_name,
        ha="right",
        va="center",
        fontsize=9.6,
        fontweight="bold" if is_aihw else "normal",
        color="#a83210" if is_aihw else INK,
        clip_on=False,
    )
    ax1.text(-3.5, idx + 0.22, sub_lbl, ha="right", va="center", fontsize=8.0, color=MUTED, clip_on=False)

    # Right panel: step-level lock-in bar + marker when n_transitions_from_D >= 10
    n_td = int(row["n_transitions_from_D"])
    lock_v = row["lock_in_rate_step"]
    if n_td >= 10 and pd.notna(lock_v):
        lv = float(lock_v)
        bar_col = "#c83e12" if is_aihw else "#dca392"
        ax2.barh(idx, lv, height=0.46, color=bar_col, alpha=0.85 if is_aihw else 0.72, edgecolor="none", zorder=2.5)
        ax2.scatter([lv], [idx], s=48, marker="s", facecolor="#7a2613", edgecolor="white", linewidths=0.7, zorder=4)
        ax2.text(
            lv + 2.8 if lv < 85 else lv - 3.6,
            idx,
            f"{lv:.1f}%",
            va="center",
            ha="left" if lv < 85 else "right",
            fontsize=8.8,
            fontweight="bold" if is_aihw else "normal",
            color=INK,
            zorder=5,
        )
    else:
        ax2.text(4.0, idx, f"few D steps (n={n_td})", va="center", ha="left", fontsize=8.2, color=MUTED)

ax2.axvline(50.0, color="#8a8985", ls=(0, (4, 3)), lw=1.1, zorder=1.5)

ax1.set_xlim(-2, 104)
ax1.set_ylim(len(sub) - 0.45, -0.55)
ax1.set_xticks([0, 25, 50, 75, 100])
ax1.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
ax1.set_yticks(ys)
ax1.set_yticklabels([""] * len(sub))
ax1.tick_params(axis="y", length=0)
ax1.set_xlabel("Share of 30-minute bursts (%)", fontsize=10.6, color=INK2, labelpad=6)
ax1.set_title("Opening niceness vs burst escalation", fontsize=11.2, fontweight="bold", color=INK, pad=8)

ax2.set_xlim(0, 108)
ax2.set_ylim(len(sub) - 0.45, -0.55)
ax2.set_xticks([0, 25, 50, 75, 100])
ax2.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
ax2.set_yticks(ys)
ax2.set_yticklabels([""] * len(sub))
ax2.tick_params(axis="y", length=0)
ax2.set_xlabel("Step lock-in P(stay in D1/D2)", fontsize=10.6, color=INK2, labelpad=6)
ax2.set_title("Post-defection lock-in (>=10 D steps)", fontsize=11.2, fontweight="bold", color=INK, pad=8)

fig.text(
    0.03,
    0.12 / H,
    "Australia's AIHW has the highest burst escalation rate of the high-volume targets (79.2%, with 58.3% including custom scripts),\n"
    "whereas Thai NSO (1.2%) and Data for India (5.6%) stay almost purely cooperative.",
    fontsize=8.8,
    color=MUTED,
    va="bottom",
    linespacing=1.35,
)

out_path.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(out_path, dpi=DPI)
print("ok", out_path)
