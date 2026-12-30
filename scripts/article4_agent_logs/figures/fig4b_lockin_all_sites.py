"""Figure 4b (DRAFT, new method) - whole-stream lock-in against chance at every site with enough D steps.

For each site with at least 10 steps from D1/D2 (scans in time order, no units), the share of D1/D2 scans followed
by another D1/D2 scan, against a shuffle of the whole stream (left, all steps) and against a shuffle within each
hour (right, steps more than 60 s apart). Holm-corrected p over 16 sites; sites with fewer than 10 steps > 60 s
apart from D are marked "too few".

Usage:
    python3 fig4b_lockin_all_sites.py results/article4_agent_logs/threads/lockin_all_sites.csv OUT.png [--dpi=200]
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
import paths  # noqa: E402
paths.add_to_path(paths.SCRIPTS_SHARED_FIGURES)
from style import setup, plt, INK, INK2, MUTED, LINE, bw, header  # noqa: E402

HARD_D = "#d4421a"
in_csv, out_path = Path(sys.argv[1]), Path(sys.argv[2])
DPI = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--dpi=")), 200))

d = pd.read_csv(in_csv)
A, B = "all steps, shuffle whole stream: ", "steps > 60 s, shuffle within hour: "
d = d.sort_values("scans", ascending=False).reset_index(drop=True)
NAMES = {"AIHW": "Australia AIHW", "UNM digital library": "UNM digital library", "DataUSA": "Data USA"}


def ptxt(p):
    return "p < 0.01" if p < 0.01 else f"p = {p:.2f}"


setup()
W = 13.6
H = 2.3 + 0.36 * len(d) + 1.15
fig = plt.figure(figsize=(W, H))
topf = header(
    fig, 0.03,
    "Every site's workarounds cluster, but beyond a minute only UNCTAD beats its hourly mix (draft)",
    "Share of proxy or script scans followed by another proxy or script on the same site (16 sites with at least 10 such steps).\n"
    "Left: all steps against a shuffle of the whole stream. Right: steps more than 60 s apart against a shuffle within each hour.",
    pad=0.6,
)
leg = fig.add_axes([0.03, topf + 0.12 / H, 0.6, 0.28 / H]); leg.axis("off"); leg.set_xlim(0, 100); leg.set_ylim(0, 1)
for lx, fc, ec, txt in [(0.5, HARD_D, INK, "Observed lock-in"), (20, "white", INK2, "Chance (shuffled)")]:
    leg.scatter([lx], [0.5], s=55, facecolor=fc, edgecolor=ec, linewidths=1.2, clip_on=False)
    leg.text(lx + 1.6, 0.5, txt, fontsize=9.6, color=INK2, va="center")

panels = [(A, "All steps vs whole-stream shuffle", 0.215), (B, "Steps > 60 s apart vs within-hour shuffle", 0.6)]
for prefix, title, x0 in panels:
    ax = fig.add_axes([x0, 1.2 / H, 0.31, topf - 1.2 / H])
    bw(ax, x_grid=True, y_grid=False)
    for i, r in d.iterrows():
        n, obs, ch, p = r[prefix + "n_steps_from_D"], r[prefix + "lock_in"], r[prefix + "chance"], r[prefix + "p_holm"]
        hl = r["site"] == "AIHW"
        if hl:
            ax.axhspan(i - 0.45, i + 0.45, color="#fdf2ee", zorder=0)
        if n < 10 or np.isnan(p):
            ax.text(2, i, f"too few steps (n = {int(n)})", fontsize=8.4, color=MUTED, va="center")
            continue
        ax.plot([100 * ch, 100 * obs], [i, i], color=LINE, lw=1.6, zorder=2)
        ax.scatter([100 * ch], [i], s=46, facecolor="white", edgecolor=INK2, linewidths=1.2, zorder=3)
        ax.scatter([100 * obs], [i], s=56, facecolor=HARD_D, edgecolor=INK, linewidths=0.7, zorder=4)
        sig = p < 0.05
        ax.text(103, i, ptxt(p), fontsize=8.5, va="center", color=INK if sig else MUTED,
                fontweight="bold" if sig else "normal", clip_on=False)
    ax.set_xlim(0, 100)
    ax.set_ylim(len(d) - 0.5, -0.5)
    ax.set_xticks([0, 25, 50, 75, 100]); ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
    ax.set_title(title, fontsize=11, fontweight="bold", color=INK, pad=8)
    ax.set_xlabel("Proxy/script followed by proxy/script", fontsize=10.2, color=INK2)
    if prefix == A:
        ax.set_yticks(range(len(d)))
        ax.set_yticklabels([f"{NAMES.get(s, s)}\n{int(n):,} scans" for s, n in zip(d["site"], d["scans"])],
                           fontsize=8.8, linespacing=1.25)
        for t, s in zip(ax.get_yticklabels(), d["site"]):
            if s == "AIHW":
                t.set_fontweight("bold"); t.set_color(HARD_D)
    else:
        ax.set_yticks([])

fig.text(0.03, 0.12 / H,
         "Holm-corrected permutation p over the 16 sites (5,000 shuffles). Whole streams, not activity threads: only AIHW, UNM and Data USA "
         "have task fingerprints, so the other\nsites can't be split into threads. "
         "Thrill Data and Mapillary (p = 0.08) are borderline on the right.", fontsize=8.6, color=MUTED, va="bottom", linespacing=1.4)
out_path.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(out_path, dpi=DPI, bbox_inches="tight", pad_inches=0.2)
print("ok", out_path)
