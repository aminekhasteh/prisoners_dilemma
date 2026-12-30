"""Figure 5b (DRAFT, new method) - AIHW results at 15, 30 and 60 minutes, activity threads next to bursts.

Solid lines = activity threads (scans asking for the same task, split at the cutoff); dashed = the old site-wide
bursts. Left: share of units that open with C and that ever reach D1/D2. Right: lock-in (D1/D2 followed by
D1/D2) with 95% unit-bootstrap CIs, plus its within-unit-hour chance level.

Usage:
    python3 fig5b_threads_vs_bursts.py results/article4_agent_logs/threads/thread_metrics.csv \
        results/article4_agent_logs/threads/lockin_tests.csv OUT.png [--dpi=200]
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
import paths  # noqa: E402
paths.add_to_path(paths.SCRIPTS_SHARED_FIGURES)
from style import setup, plt, INK, INK2, MUTED, COOP, bw, header, spread  # noqa: E402

HARD_D, SOFT_D = "#d4421a", "#e09000"
met_csv, lock_csv, out_path = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
DPI = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--dpi=")), 200))
GAPS = [15, 30, 60]

m = pd.read_csv(met_csv)
m = m[(m["site"] == "AIHW") & (m["C_filter"] == "all")]
lk = pd.read_csv(lock_csv)
lk = lk[(lk["site"] == "AIHW") & (lk["C_filter"] == "all") & (lk["steps"] == "all")]


def series(unit, col):
    return m[m["unit_type"] == unit].set_index("gap_min").reindex(GAPS)[col].to_numpy()


setup()
W, H = 13.0, 6.4
fig = plt.figure(figsize=(W, H))
topf = header(
    fig, 0.04,
    "Splitting by task steadies the escalation share; lock-in barely moves (draft, new method)",
    "Australia's AIHW at three quiet-gap cutoffs. Solid lines are activity threads (same task, split at the cutoff),\n"
    "dashed lines are the old site-wide bursts.",
    pad=0.62,
)
leg = fig.add_axes([0.04, topf + 0.12 / H, 0.9, 0.28 / H]); leg.axis("off"); leg.set_xlim(0, 100); leg.set_ylim(0, 1)
for lx, col, ls, txt in [(0.5, COOP, "-", "Open with a direct fetch"), (24, SOFT_D, "-", "Ever reach proxy/script"), (46, HARD_D, "-", "Lock-in"),
                         (58, INK2, "-", "Threads"), (70, INK2, "--", "Bursts")]:
    leg.plot([lx, lx + 3.2], [0.5, 0.5], color=col, ls=ls, lw=2.4, clip_on=False)
    leg.text(lx + 4, 0.5, txt, fontsize=9.6, color=INK2, va="center")

xs = range(3)
xt = []
for g in GAPS:
    nt = int(m[(m["unit_type"] == "thread") & (m["gap_min"] == g)]["units"].iloc[0])
    nb = int(m[(m["unit_type"] == "burst") & (m["gap_min"] == g)]["units"].iloc[0])
    xt.append(f"{g} min\n{nt} threads / {nb} bursts")

ax1 = fig.add_axes([0.07, 0.17, 0.4, topf - 0.24]); bw(ax1)
pts = {g: [] for g in range(3)}
for col, metric in [(COOP, "pct_open_C"), (SOFT_D, "pct_ever_escalate")]:
    for unit, ls in [("thread", "-"), ("burst", "--")]:
        ys = series(unit, metric)
        ax1.plot(xs, ys, ls=ls, color=col, lw=2.3, marker="o", ms=7, mfc=col if unit == "thread" else "white", mec=col, mew=1.6)
        for x, y in zip(xs, ys):
            pts[x].append((y, col, unit == "thread"))
for x, items in pts.items():
    items.sort(key=lambda t: t[0])
    pos = spread([t[0] for t in items], 2.3, lo=51, hi=84)
    for (y, col, bold), yy in zip(items, pos):
        ax1.text(x + 0.12, yy, f"{y:.0f}%", fontsize=8.8, color=col, va="center", fontweight="bold" if bold else "normal",
                 bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none"), zorder=6)
ax1.set_xticks(list(xs)); ax1.set_xticklabels(xt, fontsize=9.4)
ax1.set_xlim(-0.3, 2.45); ax1.set_ylim(50, 85)
ax1.set_ylabel("Share of units (%)", fontsize=10.4, color=INK2)
ax1.set_title("How units open and whether they escalate", fontsize=11.2, fontweight="bold", color=INK, pad=8)

ax2 = fig.add_axes([0.57, 0.17, 0.4, topf - 0.24]); bw(ax2)
for unit, ls, dx in [("thread", "-", -0.04), ("burst", "--", 0.04)]:
    a = lk[(lk["unit_type"] == unit) & lk["null"].str.startswith("A")].set_index("gap_min").reindex(GAPS)
    b = lk[(lk["unit_type"] == unit) & lk["null"].str.startswith("B")].set_index("gap_min").reindex(GAPS)
    xx = [x + dx for x in xs]
    obs = 100 * a["lock_in_observed"].to_numpy()
    ax2.vlines(xx, 100 * a["lock_in_ci_lo"], 100 * a["lock_in_ci_hi"], color=HARD_D, lw=2, alpha=0.5)
    ax2.plot(xx, obs, ls=ls, color=HARD_D, lw=2.3, marker="o", ms=7, mfc=HARD_D if unit == "thread" else "white", mec=HARD_D, mew=1.6)
    ax2.plot(xx, 100 * b["lock_in_chance_mean"].to_numpy(), ls=ls, color=MUTED, lw=1.4, marker="D", ms=5.5, mfc="white", mec=INK2)
    for x, y in zip(xx, obs):
        ax2.text(x + 0.08, y + (1.6 if unit == "thread" else -1.6), f"{y:.1f}%", fontsize=8.8,
                 color=HARD_D, va="center", fontweight="bold" if unit == "thread" else "normal")
ax2.text(1, 66.5, "Chance B (mix kept per unit-hour)", ha="center", fontsize=8.8, color=MUTED)
ax2.set_xticks(list(xs)); ax2.set_xticklabels(xt, fontsize=9.4)
ax2.set_xlim(-0.3, 2.45); ax2.set_ylim(50, 95)
ax2.set_ylabel("Proxy/script followed by proxy/script (%)", fontsize=10.4, color=INK2)
ax2.set_title("Lock-in with 95% CIs, against chance", fontsize=11.2, fontweight="bold", color=INK, pad=8)

fig.text(0.04, 0.025,
         "Threads use the 4,530 AIHW scans whose task could be read; bursts use all 4,844. CIs resample whole units (500 draws). "
         "All lock-in values are above chance B on all steps (Holm p < 0.01).",
         fontsize=8.7, color=MUTED, va="bottom")
out_path.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(out_path, dpi=DPI, bbox_inches="tight", pad_inches=0.2)
print("ok", out_path)
