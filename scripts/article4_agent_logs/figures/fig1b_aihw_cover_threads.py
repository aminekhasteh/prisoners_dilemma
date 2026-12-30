"""Figure 1b (cover, DRAFT, new method) - every AIHW activity thread at the 30-minute cutoff.

One row per activity thread (scans asking for the same task, PBS medicines or Mental health in aged care,
split where that task's stream is quiet for over 30 minutes): 55 threads, 4,530 scans with a readable task.
Same marks and window rule as fig1_aihw_cover.py: threads up to 34 scans show every scan; longer ones are
cut into 34 windows of about equal scan counts, a window is D1/D2 when more than half its scans are, and a
small red dot marks a window holding a script.

Usage:
    python3 fig1b_aihw_cover_threads.py data/article4_agent_logs/scan_fingerprints.csv OUT.png [--dpi=200]
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
import paths  # noqa: E402
paths.add_to_path(paths.SCRIPTS_SHARED_FIGURES)
from style import setup, plt, INK, INK2, MUTED, LINE, COOP, bw, header  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
from threads_common import load_threads  # noqa: E402

SOFT_D, HARD_D, C_MIX = "#e09000", "#d4421a", "#8fb8e8"
N_SLOTS = 34
TASK_NAME = {"PBS": "PBS medicines", "MH": "Mental health"}

fp_csv, out_path = Path(sys.argv[1]), Path(sys.argv[2])
DPI = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--dpi=")), 200))

x = load_threads(fp_csv, "AIHW", 30)
th = (x.groupby("thread").agg(task=("task", "first"), start=("ts", "min"), n=("t", "size"), burst=("burst", "first"),
                              n_d1=("state_rank", lambda s: int((s == 1).sum())),
                              n_d2=("state_rank", lambda s: int((s == 2).sum())))
      .sort_values("start").reset_index())
assert len(th) == 55, f"Expected 55 AIHW threads at 30 min, got {len(th)}"


def slot_states(ranks: np.ndarray):
    if len(ranks) <= N_SLOTS:
        return [({0: "C", 1: "D1", 2: "D2"}[int(r)], False) for r in ranks]
    out = []
    for b in np.array_split(ranks, N_SLOTS):
        c = np.bincount(b, minlength=3)
        p_d = (b >= 1).mean()
        kind = ("D2" if c[2] >= c[1] else "D1") if p_d > 0.5 else ("C_mix" if p_d > 0 else "C")
        out.append((kind, kind != "D2" and c[2] > 0))
    return out


MARK = {"C": ("o", COOP, 30), "C_mix": ("o", C_MIX, 30), "D1": ("D", SOFT_D, 28), "D2": ("s", HARD_D, 32)}

setup()
W, ROW = 13.6, 0.205
H = 2.55 + ROW * len(th) + 1.15
fig = plt.figure(figsize=(W, H))
topf = header(
    fig, 0.025,
    "How 55 activity threads against Australia's AIHW portal unfolded (draft, new method)",
    "Each row is one activity thread: scans asking for the same task, split where that task goes quiet for 30 minutes\n"
    "(4,530 scans whose task could be read, May 18 to June 21, 2026). A thread can still hold more than one sender.\n"
    "Threads up to 34 scans show every scan; longer ones are cut into 34 windows of about equal scan counts.",
    pad=0.55,
)
leg = fig.add_axes([0.025, topf + 0.1 / H, 0.94, 0.28 / H]); leg.axis("off"); leg.set_xlim(0, 100); leg.set_ylim(0, 1)
for lx, k, txt in [(0.8, "C", "Direct fetch"), (16, "C_mix", "Mostly direct window"), (32, "D1", "Proxy"),
                   (45, "D2", "Custom script"), (63, "dot", "Window holds a script")]:
    if k == "dot":
        leg.scatter([lx], [0.5], s=18, color=HARD_D, edgecolor="white", linewidths=0.5, clip_on=False)
    else:
        mk, col, s = MARK[k]
        leg.scatter([lx], [0.5], s=s * 1.5, marker=mk, facecolor=col, edgecolor=INK, linewidths=0.6, clip_on=False)
    leg.text(lx + 1.2, 0.5, txt, fontsize=9.6, color=INK2, va="center")

LEFT, RIGHT, BOTTOM = 3.0, 1.95, 1.2
ax = fig.add_axes([LEFT / W, BOTTOM / H, 1 - (LEFT + RIGHT) / W, topf - BOTTOM / H])
bw(ax, x_grid=True, y_grid=False)
for i, r in th.iterrows():
    y = i + 1
    ranks = x[x["thread"] == r["thread"]].sort_values(["ts", "report_id"])["state_rank"].to_numpy()
    toks = slot_states(ranks)
    if len(toks) > 1:
        ax.plot([1, len(toks)], [y, y], color=LINE, lw=0.8, zorder=2)
    for xp, (k, dot) in enumerate(toks, start=1):
        mk, col, s = MARK[k]
        ax.scatter([xp], [y], s=s, marker=mk, facecolor=col, edgecolor=INK, linewidths=0.5, zorder=4)
        if dot:
            ax.scatter([xp + 0.27], [y - 0.3], s=9, color=HARD_D, edgecolor="white", linewidths=0.4, zorder=5)
    ax.text(-0.5, y, f"T{y:02d}  #{int(r['burst']):02d}  {TASK_NAME[r['task']]:<13}  {r['start']:%m-%d %H:%M}", ha="right", va="center",
            fontsize=7.9, color=INK2, family="DejaVu Sans Mono", clip_on=False)
    tag = f"{r['n']:,} scan{'s' if r['n'] != 1 else ''}" + (" (all direct)" if r["n_d1"] + r["n_d2"] == 0
                                                         else f" ({r['n_d1']} proxy, {r['n_d2']} script)")
    hot = r["n_d1"] + r["n_d2"] > 0
    ax.text(N_SLOTS + 0.9, y, tag, ha="left", va="center", fontsize=7.9,
            color="#a83210" if r["n_d2"] else (SOFT_D if hot else "#235796"), clip_on=False)
ax.set_xlim(0.3, N_SLOTS + 0.7)
ax.set_ylim(len(th) + 0.7, 0.3)
ax.set_yticks([])
ax.set_xticks([1, 5, 10, 15, 20, 25, 30, 34])
ax.tick_params(axis="x", labelsize=9.6)
ax.set_xlabel("Scan step in order (1 to 34 scans, or 34 windows of about equal scan counts for longer threads)",
              fontsize=10.6, color=INK2, labelpad=6)

n_c = int((x.groupby("thread")["state_rank"].first() == 0).sum())
n_esc = int((th["n_d1"] + th["n_d2"] > 0).sum())
n_d2 = int((th["n_d2"] > 0).sum())
fig.text(0.025, 0.14 / H,
         f"T = thread, sorted by start time (UTC); # = the old burst it falls in (each thread sits inside one burst). Of 55 threads, {n_c} ({100 * n_c / 55:.0f}%) open with a direct fetch, {n_esc} ({100 * n_esc / 55:.0f}%) "
         f"ever reach a proxy or script and {n_d2} include a script.\n314 scans with no readable task are left out, so burst #01 (one scan) has no thread.",
         fontsize=8.9, color=MUTED, va="bottom")
out_path.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(out_path, dpi=DPI, bbox_inches="tight", pad_inches=0.2)
print("ok", out_path)
