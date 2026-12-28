"""Figure 1 (Cover) — Chronological strip of all 24 AIHW 30-minute episodes (4,844 scans).

Shows every AIHW episode from May 18 to June 21, 2026 as a normalized sequence of up to 36 chronological
tokens (exact scans when n <= 34; 34 consecutive bins with equal scan counts when n > 34), encoding Cooperate (C, blue circle),
Soft Defection / Indirection (D1, amber diamond), and Hard Defection / Custom Script (D2, vermilion brick).

Usage:
    python3 fig1_aihw_cover.py data/article4_agent_logs/figure_inputs/aihw_events_30m.csv \
        results/article4_agent_logs/episodes_30m.csv plots/article4_agent_logs/article4_cover_aihw_timeline.png
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.patches import Circle, Polygon, Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
import paths  # noqa: E402
paths.add_to_path(paths.SCRIPTS_SHARED_FIGURES)
from style import setup, plt, INK, INK2, MUTED, LINE, COOP, bw, header  # noqa: E402

SOFT_D = "#e09000"   # D1: indirection / proxy workaround (amber)
HARD_D = "#d4421a"   # D2: custom_program / submitted script (deep vermilion)
N_SLOTS = 34

events_csv = Path(sys.argv[1])
episodes_csv = Path(sys.argv[2])
out_path = Path(sys.argv[3])
DPI = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--dpi=")), 200))

ev = pd.read_csv(events_csv)
ep_all = pd.read_csv(episodes_csv)
ep = ep_all[ep_all["data_source"] == "AIHW"].copy()
ep["ep_num"] = ep["episode_id"].str.extract(r"ep(\d+)$").astype(int)
ep = ep.sort_values("ep_num").reset_index(drop=True)
assert len(ep) == 24, f"Expected 24 AIHW 30m episodes, got {len(ep)}"


def slot_states(sub: pd.DataFrame, max_slots: int = N_SLOTS) -> list[tuple[str, float, bool]]:
    """Return (state, share_defect, holds_script) for up to max_slots windows in scan order.

    Episodes with more than max_slots scans are cut into max_slots consecutive windows holding
    near-equal numbers of scans (sizes differ by at most one). Majority rule: a window is
    D1 or D2 if more than half of its scans are D1/D2 (whichever of the two is more common, ties go to D2),
    otherwise C ("C_mix" if any D1/D2 is inside). holds_script flags a window with at least one
    D2 scan that is not itself drawn as D2, so rare scripts stay visible as a small red dot.
    """
    ranks = sub["state_rank"].to_numpy(dtype=int)
    n = len(ranks)
    if n <= max_slots:
        return [({0: "C", 1: "D1", 2: "D2"}[int(r)], 0.0 if r == 0 else 1.0, False) for r in ranks]
    out = []
    for b in np.array_split(ranks, max_slots):
        if len(b) == 0:
            continue
        counts = np.bincount(b, minlength=3)
        p_d = float((b >= 1).mean())
        if p_d > 0.50:
            kind = "D2" if counts[2] >= counts[1] else "D1"
        elif p_d > 0.0:
            kind = "C_mix"
        else:
            kind = "C"
        out.append((kind, p_d, kind != "D2" and counts[2] > 0))
    return out


def draw_token(ax, x: float, y: float, kind: str, p_d: float) -> None:
    if kind == "C":
        ax.scatter([x], [y], s=54, marker="o", facecolor=COOP, edgecolor=INK, linewidths=0.65, zorder=4)
    elif kind == "C_mix":
        ax.scatter([x], [y], s=54, marker="o", facecolor="#8fb8e8", edgecolor=INK, linewidths=0.65, zorder=4)
    elif kind == "D1":
        ax.scatter([x], [y], s=52, marker="D", facecolor=SOFT_D, edgecolor=INK, linewidths=0.65, zorder=4.3)
    else:  # D2
        ax.scatter([x], [y], s=60, marker="s", facecolor=HARD_D, edgecolor=INK, linewidths=0.7, zorder=4.6)


setup()
W, H = 13.6, 9.6
fig = plt.figure(figsize=(W, H))
topf = header(
    fig,
    0.025,
    "How 24 bursts of activity against Australia's AIHW portal unfolded over time",
    "Each row is one burst of activity split at 30-minute quiet gaps (4,844 urlquery.net scans, May 18 to June 21, 2026). Bursts up to\n"
    "34 scans show every scan in order, while larger ones are cut into 34 windows in order, each holding about the same number of scans.\n"
    "A window is D1 or D2 (whichever is more common) when more than half its scans are, and a small red dot marks any window holding a script.",
    key=None,
    pad=0.52,
)

LEFT, RIGHT, BOTTOM = 2.05, 2.75, 0.96
ax = fig.add_axes([LEFT / W, BOTTOM / H, 1 - (LEFT + RIGHT) / W, topf - BOTTOM / H])
bw(ax, x_grid=True, y_grid=False)

# Custom clean key row right above panel
ky = topf + 0.22 / H
fig.lines.clear()
leg_ax = fig.add_axes([0.025, topf + 0.08 / H, 0.94, 0.30 / H])
leg_ax.set_xlim(0, 100)
leg_ax.set_ylim(0, 1)
leg_ax.axis("off")
leg_items = [
    (0.8, "o", COOP, "Cooperate (direct fetch, C)"),
    (21.0, "o", "#8fb8e8", "Mostly C window (some D1/D2)"),
    (42.0, "D", SOFT_D, "Soft defection (proxy, D1)"),
    (61.5, "s", HARD_D, "Hard defection (custom script, D2)"),
    (85.0, ".", HARD_D, "Window holds a script"),
]
for lx, mk, col, txt in leg_items:
    if mk == ".":
        leg_ax.scatter([lx], [0.5], s=20, marker="o", facecolor=col, edgecolor="white", linewidths=0.5, clip_on=False)
    else:
        leg_ax.scatter([lx], [0.5], s=58, marker=mk, facecolor=col, edgecolor=INK, linewidths=0.7, clip_on=False)
    leg_ax.text(lx + 1.35, 0.5, txt, fontsize=9.6, color=INK2, va="center", ha="left")

# Shaded bands highlighting the 3 narrative phases across episodes
ax.axhspan(0.5, 3.5, facecolor="#f2f7fd", edgecolor="none", zorder=0.5)
ax.axhspan(12.5, 16.5, facecolor="#fdf2ee", edgecolor="none", zorder=0.5)
ax.axhspan(20.5, 24.5, facecolor="#fdf5ef", edgecolor="none", zorder=0.5)

for idx, row in ep.iterrows():
    ep_num = int(row["ep_num"])
    y = ep_num
    sub = ev[ev["ep_num"] == ep_num].sort_values("step_idx")
    tokens = slot_states(sub, N_SLOTS)
    xs = list(range(1, len(tokens) + 1))

    # Thin spine connecting multi-step episode tokens
    if len(xs) > 1:
        ax.plot([xs[0], xs[-1]], [y, y], color=LINE, lw=1.0, zorder=2)

    for x_pos, (knd, p_d, has_script) in zip(xs, tokens):
        draw_token(ax, x_pos, y, knd, p_d)
        if has_script:
            ax.scatter([x_pos + 0.26], [y - 0.26], s=13, marker="o", facecolor=HARD_D,
                       edgecolor="white", linewidths=0.5, zorder=5)

    # Left label: Episode number + UTC date/time
    dt_str = str(row["start_utc"])[:16].replace("T", " ")
    lbl_left = f"#{ep_num:02d}  {dt_str[5:]}"
    is_bold = row["n_events"] >= 200 or ep_num in (4, 13, 14)
    ax.text(-0.55, y, lbl_left, ha="right", va="center", fontsize=8.9,
            fontweight="bold" if is_bold else "normal", color=INK if is_bold else INK2, clip_on=False)

    # Right summary: total scans + breakdown
    n_ev = int(row["n_events"])
    sw = "scan" if n_ev == 1 else "scans"
    n_d1 = int(row["n_D1"])
    n_d2 = int(row["n_D2"])
    if n_d1 == 0 and n_d2 == 0:
        tag = f"{n_ev:,} {sw} (100% C)"
        tcol = "#235796"
    elif n_d2 > 0:
        tag = f"{n_ev:,} {sw} ({n_d1} D1, {n_d2} D2)"
        tcol = "#a83210" if (row["start_state"] != "C" or n_ev >= 290) else INK2
    else:
        tag = f"{n_ev:,} {sw} ({n_d1} D1)"
        tcol = "#8f5c00"
    ax.text(N_SLOTS + 0.85, y, tag, ha="left", va="center", fontsize=8.8,
            fontweight="bold" if is_bold else "normal", color=tcol, clip_on=False)

# Editorial callouts inside open right-side space of early/short episodes (zero overlap with short rows!)
arrow_kw = dict(arrowstyle="-|>,head_length=0.5,head_width=0.28", color=INK, lw=0.95, shrinkA=2, shrinkB=3)

ax.text(13.5, 2.0, "1. Calm opening probes (#01 to #03)\nPure direct fetches with zero workarounds or scripts",
        fontsize=8.9, color=INK, va="center", ha="left",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="white", edgecolor="#c7d9f0", lw=0.8), zorder=6)
ax.annotate("", xy=(6.4, 2.0), xytext=(13.2, 2.0),
            arrowprops={**arrow_kw, "connectionstyle": "arc3,rad=0.0"}, zorder=6)

ax.text(18.0, 4.3, "2. First script escalation (#04)\n3 direct fetches, a script at scan 4, 8 more fetches, then D1 and D2",
        fontsize=8.9, color=INK, va="center", ha="left",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="white", edgecolor="#e6c49f", lw=0.8), zorder=6)
ax.annotate("", xy=(14.4, 4.0), xytext=(17.7, 4.25),
            arrowprops={**arrow_kw, "connectionstyle": "arc3,rad=-0.08"}, zorder=6)

ax.text(8.2, 13.0, "3. Hostile openings (#13 to #16 start with a script or proxy; #13 and #14 never fetch directly)",
        fontsize=8.6, color=INK, va="center", ha="left",
        bbox=dict(boxstyle="round,pad=0.22", facecolor="white", edgecolor="#eabcae", lw=0.8), zorder=6)
ax.annotate("", xy=(5.55, 13.0), xytext=(7.95, 13.0),
            arrowprops={**arrow_kw, "connectionstyle": "arc3,rad=0.0"}, zorder=6)

ax.set_xlim(0.2, N_SLOTS + 0.8)
ax.set_ylim(24.8, 0.2)
ax.set_xticks([1, 5, 10, 15, 20, 25, 30, 34])
ax.set_xticklabels(["1", "5", "10", "15", "20", "25", "30", "34"])
ax.set_yticks([])
ax.tick_params(axis="x", labelsize=9.8)
ax.set_xlabel("Scan step in order (1 to 34 scans, or 34 windows of about equal scan counts for larger bursts)", fontsize=10.8, color=INK2, labelpad=7)

fig.text(
    0.025,
    0.14 / H,
    "A burst can mix scans from more than one sender (timestamps in UTC). Out of 24 AIHW bursts, 66.7% start in C, 79.2% move to D1 or D2, and 58.3% include a custom script.",
    fontsize=8.9,
    color=MUTED,
    va="bottom",
)

out_path.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(out_path, dpi=DPI, bbox_inches="tight", pad_inches=0.2)
print("ok", out_path)
