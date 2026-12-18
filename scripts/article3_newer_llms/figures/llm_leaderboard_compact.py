"""Compact 11-row LLM eval scoreboard: one row per 2026-tested model at its best memory depth, with memory-1 starting rank.

Uses the exact composite score of llm_leaderboard.py: equal-weighted average of mean rank out of N (313 with Fable) across
no noise (100 tournaments over five lengths), 1% noise (13 tournaments) and 5% noise (7). Lower is better.
Only memory-1 and memory-2 strategies compete for a model's best version (Amin's doc comment, 18 Dec 2026: "let's not
show memory-3"), and there is no footnote (same comment); the article text explains the averaging. Each row shows only
the best version, named next to the model, with a 95% confidence interval (Amin, same day: "let's add confidence
interval to the plots, and also not include memory-2 or memory-3 in the plot. instead include the best performing
method ... on the y-axis").

The interval is a stratified bootstrap over tournaments (B = 10,000, fixed seed): within each cell (each of the five
no-noise game lengths, 20 tournaments each; 1% noise, 13; 5% noise, 7) the tournaments are drawn again with
replacement, the cell means and the composite are recomputed, and the 2.5th and 97.5th percentiles are kept. It covers
the tournament-to-tournament randomness only, not the uncertainty of the elicited strategies themselves.

Usage: python3 llm_leaderboard_compact.py data/new_ranks.csv out.png --results=RESULTS_DIR [--dpi=200]
RESULTS_DIR holds standard_per_tournament.csv, noise1_per_tournament.csv and noise5_per_tournament.csv."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from matplotlib.patches import Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
import paths  # noqa: E402
paths.add_to_path(paths.SCRIPTS_SHARED_FIGURES)
from style import (setup, plt, INK, INK2, MUTED, GREY, TFT, header, bw,  # noqa: E402
                   color_of, label, plays_like, tft_line, twin_line)

r = pd.read_csv(sys.argv[1])
out = sys.argv[2]
DPI = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--dpi=")), 200))
RES = Path(next(a.split("=", 1)[1] for a in sys.argv if a.startswith("--results=")))
N = int(r.players.max())
KEYS = ["slen", "n1", "n5"]
for k, expected_n in {"slen": 100, "n1": 13, "n5": 7}.items():
    assert int(r[r.setting == k].tournaments.max()) == expected_n, k

p = r[r.setting.isin(KEYS)].pivot_table(index=["Name", "model", "memory"], columns="setting", values="mean_rank")
p["score"] = p[KEYS].mean(axis=1)
p = p.reset_index()

PAL = {"GPT-5", "Claude Sonnet 4", "GPT-4o", "Gemini 2.5 Pro", "Llama 3.3 70B"}
MEMORIES = (1, 2)   # memory-3 is left out (Amin, 18 Dec 2026)
ours = p[p.Name.str.startswith("LLM") & ~p.model.isin(PAL) & p.memory.isin(MEMORIES)].copy()

rows = []
for m, grp in ours.groupby("model"):
    best = grp.sort_values("score").iloc[0]
    rows.append(dict(
        model=m,
        best_score=float(best.score),
        best_mem=int(best.memory),
        best_name=best.Name,
    ))
board = pd.DataFrame(rows).sort_values("best_score").reset_index(drop=True)

# 95% intervals: stratified bootstrap over tournaments (see the docstring)
std = pd.read_csv(RES / "standard_per_tournament.csv")
CELLS = [("slen", g) for _, g in std.groupby("turns")] + [
    ("n1", pd.read_csv(RES / "noise1_per_tournament.csv").query("turns == 63")),
    ("n5", pd.read_csv(RES / "noise5_per_tournament.csv").query("turns == 63"))]
WHO = list(board.best_name) + [TFT]
mats = [(k, g.pivot_table(index="seed", columns="Name", values="rank")[WHO].to_numpy()) for k, g in CELLS]
assert [len(m) for _, m in mats] == [20] * 5 + [13, 7]


def composite(means):
    return (np.mean(means[:5], axis=0) + means[5] + means[6]) / 3


point = composite([m.mean(axis=0) for _, m in mats])
assert np.allclose(point[:-1], board.best_score) and np.isclose(point[-1], p[p.Name == TFT].score.iloc[0]), \
    "the per-tournament files do not give the scores in new_ranks.csv"
rng = np.random.default_rng(2026)
boots = np.array([composite([m[rng.integers(0, len(m), len(m))].mean(axis=0) for _, m in mats]) for _ in range(10000)])
lo, hi = np.percentile(boots, [2.5, 97.5], axis=0)
board["lo"], board["hi"] = lo[:-1], hi[:-1]
assert max(np.max(point - lo), np.max(hi - point)) < 1, "an interval is now wider than one place (the subtitle says not)"

tft = float(p[p.Name == TFT].score.iloc[0])
grudger = float(p[p.Name == "k34r"].score.iloc[0])
alld = float(p[p.Name == "Defector"].score.iloc[0])
top = board.iloc[0]

setup()
ROW = 0.56
W, LEFT, RIGHT, HEAD, BOTTOM = 11.6, 4.95, 0.35, 1.95, 0.75
H = HEAD + ROW * (len(board) + 0.8) + BOTTOM
fig = plt.figure(figsize=(W, H))
topf = header(
    fig, 0.02,
    "LLM eval scoreboard across all tournaments (best version per model)",
    f"Composite score = equal average of mean rank out of {N} across no noise (100 tournaments over five lengths),\n"
    "1% noise (13 tournaments) and 5% noise (7). Lower is better. Each model is shown at its best memory depth.\n"
    "Black whiskers are 95% confidence intervals from resampling the tournaments, none wider than one place either side.",
    [("twin", INK2, "Grudger / Always Defect"), ("tft", GREY, "Tit for Tat")],
    pad=0.22,
)
ax = fig.add_axes([LEFT / W, BOTTOM / H, 1 - (LEFT + RIGHT) / W, topf - BOTTOM / H])
n = len(board)

# Subtle "Beats Tit for Tat" zone on the right
ax.add_patch(Rectangle((tft, -1.3), -24 - tft, n + 1.3, facecolor="#f3f7fc", edgecolor="none", zorder=0))

# Reference lines (Tit for Tat + paired classics)
tft_line(ax, [tft, tft], [-0.85, n - 0.3], zorder=3.5)
ax.text(tft, -0.9, f"Tit for Tat {tft:.1f}", ha="center", va="bottom", fontsize=9.3, color=INK2,
        bbox=dict(facecolor="white", edgecolor="none", pad=1.0), zorder=6)
ax.text(tft - 6, -0.5, "Beats Tit for Tat →", ha="left", va="center", fontsize=8.8,
        fontweight="bold", color="#235796", zorder=4)

gcol = color_of("Claude Haiku 5.5")
twin_line(ax, [grudger, grudger], [-0.7, n - 0.2], gcol, lw=1.9, zorder=3.5)
ax.text(grudger, n - 0.12, f"Grudger {grudger:.1f}", ha="center", va="top", fontsize=8.8, color=gcol,
        bbox=dict(facecolor="white", edgecolor="none", pad=0.9), zorder=6)

dcol = color_of("Claude Sonnet 5.5")
twin_line(ax, [alld, alld], [-0.7, n - 0.2], dcol, lw=1.9, zorder=3.5)
ax.text(alld, n - 0.12, f"Always Defect {alld:.1f}", ha="center", va="top", fontsize=8.8, color=dcol,
        bbox=dict(facecolor="white", edgecolor="none", pad=0.9), zorder=6)

for i, row in board.iterrows():
    y = i
    c = color_of(row.model)
    ax.barh(y, N - row.best_score, left=row.best_score, height=0.52, color=c, alpha=0.88, edgecolor="none", zorder=3)
    ax.errorbar(row.best_score, y, xerr=[[row.best_score - row.lo], [row.hi - row.best_score]], fmt="none",
                ecolor=INK, elinewidth=1.6, capsize=4.5, capthick=1.6, zorder=6)
    ax.text(row.hi - 3.5, y, f"{row.best_score:.1f}", ha="left", va="center", fontsize=10.2,
            color=INK, fontweight="bold" if i == 0 else "normal",
            bbox=dict(facecolor="white", edgecolor="none", pad=0.7), zorder=6.5)

    tr = ax.get_yaxis_transform()
    ax.annotate(f"{i + 1}", (0, y), xycoords=tr, xytext=(-LEFT * 72 + 14, 0), textcoords="offset points",
                ha="left", va="center", fontsize=11.0, fontweight="bold", color=MUTED, annotation_clip=False)
    ax.annotate(f"{label(row.model)}, memory-{row.best_mem}", (0, y), xycoords=tr, xytext=(-LEFT * 72 + 44, 5.5), textcoords="offset points",
                ha="left", va="center", fontsize=10.8, fontweight="bold" if i == 0 else "semibold", color=INK,
                annotation_clip=False)
    sub = plays_like(row.model)
    ax.annotate(sub, (0, y), xycoords=tr, xytext=(-LEFT * 72 + 44, -6.5), textcoords="offset points",
                ha="left", va="center", fontsize=9.0, color=MUTED, annotation_clip=False)

ax.set_xlim(N, -24)
ax.set_xticks([N, 250, 200, 150, 100, 50, 1])
ax.set_ylim(n + 0.45, -1.25)
ax.set_yticks(range(n), [""] * n)
bw(ax, y_grid=False)
ax.tick_params(axis="y", length=0); ax.tick_params(axis="x", labelsize=10.5)
ax.set_xlabel(f"Composite score out of {N} (1 = best)", fontsize=11.5, color=INK2, labelpad=8)
fig.savefig(out, dpi=DPI)
assert set(board.best_mem) <= set(MEMORIES)
for _, row in board.iterrows():
    print(f"  {row.model}, memory-{row.best_mem}: {row.best_score:.1f} [{row.lo:.1f}, {row.hi:.1f}]")
print(f"  Tit for Tat: {tft:.1f} [{lo[-1]:.1f}, {hi[-1]:.1f}]")
print("ok", out, len(board), "models")
