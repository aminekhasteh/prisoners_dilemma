"""Figure 3b (DRAFT, new method) - is AIHW lock-in more than chance, and does the wait come with escalation?

Left: share of D1/D2 scans followed by another D1/D2 scan in the same unit (lock-in), for activity threads and
the old 30-minute bursts, on all steps and on steps more than 60 s apart. Each row shows the observed value with
its 95% CI (500 unit-bootstrap draws) next to two chance levels from 5,000 shuffles: A keeps each unit's mix of classes,
B also keeps each unit-hour's mix. Holm-corrected p against B is printed on the right.
Right: median wait before the next scan inside AIHW threads, for C to C, C to D and D to C steps, with the
within-thread permutation tests (Holm).

Inputs come from scripts/article4_agent_logs/activity_threads.py.

Usage:
    python3 fig3b_lockin_chance_pause.py results/article4_agent_logs/threads/lockin_tests.csv \
        results/article4_agent_logs/threads/pause_tests_threads.csv OUT.png [--dpi=200]
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
import paths  # noqa: E402
paths.add_to_path(paths.SCRIPTS_SHARED_FIGURES)
from style import setup, plt, INK, INK2, MUTED, LINE, COOP, bw, header  # noqa: E402

HARD_D, SOFT_D = "#d4421a", "#e09000"
lock_csv, pause_csv, out_path = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
DPI = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--dpi=")), 200))

lk = pd.read_csv(lock_csv)
lk = lk[(lk["site"] == "AIHW") & (lk["C_filter"] == "all") & (lk["gap_min"] == 30)]
pa = pd.read_csv(pause_csv)
pa = pa[(pa["site"] == "AIHW") & (pa["gap_min"] == 30)].set_index("comparison")

ROWS = [("thread", "all", "Threads, all steps"), ("thread", "gap > 60 s", "Threads, steps > 60 s apart"),
        ("burst", "all", "Bursts, all steps"), ("burst", "gap > 60 s", "Bursts, steps > 60 s apart")]


def pick(unit, steps, null):
    r = lk[(lk["unit_type"] == unit) & (lk["steps"] == steps) & (lk["null"].str.startswith(null))]
    assert len(r) == 1, (unit, steps, null)
    return r.iloc[0]


def ptxt(p):
    return "p < 0.01" if p < 0.01 else f"p = {p:.2f}"


setup()
W, H = 13.6, 6.6
fig = plt.figure(figsize=(W, H))
topf = header(
    fig, 0.035,
    "AIHW lock-in beats chance only through fast runs and hour-to-hour shifts (draft, new method)",
    "Left: how often a proxy or script scan is followed by another proxy or script in the same unit, against two shuffled baselines.\n"
    "Right: median wait before the next scan inside activity threads. Any change of class waits longer, in either direction.",
    pad=0.6,
)
leg = fig.add_axes([0.035, topf + 0.12 / H, 0.6, 0.28 / H]); leg.axis("off"); leg.set_xlim(0, 100); leg.set_ylim(0, 1)
for lx, mk, fc, ec, txt in [(0.5, "o", HARD_D, INK, "Observed (95% CI)"), (24, "o", "white", MUTED, "Chance A: mix kept per unit"),
                            (58, "D", "white", INK2, "Chance B: mix kept per unit-hour")]:
    leg.scatter([lx], [0.5], s=55, marker=mk, facecolor=fc, edgecolor=ec, linewidths=1.2, clip_on=False)
    leg.text(lx + 1.6, 0.5, txt, fontsize=9.6, color=INK2, va="center")

ax1 = fig.add_axes([0.235, 0.2, 0.40, topf - 0.25])
bw(ax1, x_grid=True, y_grid=False)
for i, (unit, steps, name) in enumerate(ROWS):
    a, b = pick(unit, steps, "A"), pick(unit, steps, "B")
    y = i
    obs, lo, hi = 100 * a["lock_in_observed"], 100 * a["lock_in_ci_lo"], 100 * a["lock_in_ci_hi"]
    ax1.plot([lo, hi], [y, y], color=HARD_D, lw=2.2, alpha=0.55, zorder=3, solid_capstyle="round")
    ax1.scatter([100 * a["lock_in_chance_mean"]], [y], s=60, facecolor="white", edgecolor=MUTED, linewidths=1.3, zorder=4)
    ax1.scatter([100 * b["lock_in_chance_mean"]], [y], s=55, marker="D", facecolor="white", edgecolor=INK2, linewidths=1.3, zorder=4)
    ax1.scatter([obs], [y], s=75, facecolor=HARD_D, edgecolor=INK, linewidths=0.8, zorder=5)
    ax1.text(obs, y - 0.27, f"{obs:.1f}%", ha="center", va="bottom", fontsize=9.4, fontweight="bold", color=HARD_D)
    sig = b["p_holm"] < 0.05
    ax1.text(101.5, y, f"vs B: {ptxt(b['p_holm'])}", ha="left", va="center", fontsize=9.2,
             color=INK if sig else MUTED, fontweight="bold" if sig else "normal", clip_on=False)
ax1.set_yticks(range(len(ROWS)))
ax1.set_yticklabels([f"{r[2]}\n{int(pick(r[0], r[1], 'A')['n_steps_from_D']):,} steps from proxy/script" for r in ROWS],
                    fontsize=9.8, linespacing=1.5)
ax1.set_ylim(len(ROWS) - 0.5, -0.6)
ax1.set_xlim(35, 100)
ax1.axhline(1.5, color=LINE, lw=0.8)
ax1.set_xlabel("Lock-in: proxy/script followed by proxy/script (%)", fontsize=10.4, color=INK2)
ax1.set_title("Lock-in against chance (AIHW, 30-minute cutoff)", fontsize=11.2, fontweight="bold", color=INK, pad=8)

ax2 = fig.add_axes([0.82, 0.2, 0.165, topf - 0.25])
bw(ax2, x_grid=True, y_grid=False)
cc = pa.loc["C->D vs C->C", "median_wait_second_sec"]
cd = pa.loc["C->D vs C->C", "median_wait_first_sec"]
dc = pa.loc["D->C vs C->D", "median_wait_first_sec"]
bars = [("Direct to\ndirect", cc, COOP), ("Direct to\nproxy/script", cd, HARD_D), ("Proxy/script\nto direct", dc, SOFT_D)]
for i, (lab, v, col) in enumerate(bars):
    ax2.barh(i, v, height=0.55, color=col, edgecolor=INK, linewidth=0.6, zorder=3)
    ax2.text(v + 2, i, f"{v:.0f} s", va="center", fontsize=10, color=INK, fontweight="bold")
ax2.set_yticks(range(3)); ax2.set_yticklabels([b[0] for b in bars], fontsize=10.2)
ax2.set_ylim(2.6, -0.6); ax2.set_xlim(0, 112)
ax2.set_xticks([0, 25, 50, 75, 100]); ax2.set_xlabel("Median wait before the step (s)", fontsize=10.4, color=INK2)
ax2.set_title("Wait before the next scan", fontsize=11.2, fontweight="bold", color=INK, pad=8)
p1, p2 = pa.loc["C->D vs C->C", "p_holm"], pa.loc["D->C vs C->D", "p_holm"]
ax2.annotate("", xy=(90, 0.05), xytext=(90, 0.95), arrowprops=dict(arrowstyle="-", color=INK2, lw=0.9))
ax2.text(92, 0.5, ptxt(p1), fontsize=8.6, color=INK, va="center", rotation=90)
ax2.annotate("", xy=(102, 1.05), xytext=(102, 1.95), arrowprops=dict(arrowstyle="-", color=INK2, lw=0.9))
ax2.text(104, 1.5, f"p = {p2:.1f}" if p2 >= 0.995 else ptxt(p2), fontsize=8.6, color=MUTED, va="center", rotation=90, clip_on=False)

fig.text(0.035, 0.03,
         "Holm-corrected permutation tests (5,000 shuffles). Threads = scans asking for the same task, split at 30 quiet minutes; "
         "bursts = the old site-wide 30-minute split.\nAbove 60 s, a proxy or script is followed by another about as often as that hour's mix predicts. "
         f"Waits: {int(pa.loc['C->D vs C->C', 'n_first'])} direct-to-proxy/script, {int(pa.loc['C->D vs C->C', 'n_second']):,} direct-to-direct and "
         f"{int(pa.loc['D->C vs C->D', 'n_first'])} proxy/script-to-direct steps.",
         fontsize=8.8, color=MUTED, va="bottom", linespacing=1.4)
out_path.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(out_path, dpi=DPI, bbox_inches="tight", pad_inches=0.2)
print("ok", out_path)
