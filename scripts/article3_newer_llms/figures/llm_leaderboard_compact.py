"""Compact 11-row LLM eval scoreboard: one row per 2026-tested model at its best memory depth, with memory-1 starting rank.

Uses the exact composite score of llm_leaderboard.py: equal-weighted average of mean rank out of N (313 with Fable) across
no noise (100 tournaments over five lengths), 1% noise (13 tournaments) and 5% noise (7). Lower is better.

Usage: python3 llm_leaderboard_compact.py data/new_ranks.csv out.png [--results=RESULTS_DIR] [--dpi=200]"""
import sys
from pathlib import Path
import pandas as pd
from matplotlib.patches import Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
import paths  # noqa: E402
paths.add_to_path(paths.SCRIPTS_SHARED_FIGURES)
from style import (setup, plt, INK, INK2, MUTED, GREY, TFT, header, bw,  # noqa: E402
                   color_of, label, plays_like, tft_line, diamonds, twin_line)

r = pd.read_csv(sys.argv[1])
out = sys.argv[2]
DPI = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--dpi=")), 200))
RES = next((Path(a.split("=", 1)[1]) for a in sys.argv if a.startswith("--results=")), None)
N = int(r.players.max())
KEYS = ["slen", "n1", "n5"]
for k, expected_n in {"slen": 100, "n1": 13, "n5": 7}.items():
    assert int(r[r.setting == k].tournaments.max()) == expected_n, k

p = r[r.setting.isin(KEYS)].pivot_table(index=["Name", "model", "memory"], columns="setting", values="mean_rank")
p["score"] = p[KEYS].mean(axis=1)
p = p.reset_index()

PAL = {"GPT-5", "Claude Sonnet 4", "GPT-4o", "Gemini 2.5 Pro", "Llama 3.3 70B"}
ours = p[p.Name.str.startswith("LLM") & ~p.model.isin(PAL)].copy()

rows = []
for m, grp in ours.groupby("model"):
    best = grp.sort_values("score").iloc[0]
    m1 = grp[grp.memory == 1].iloc[0]
    rows.append(dict(
        model=m,
        best_score=float(best.score),
        best_mem=int(best.memory),
        m1_score=float(m1.score),
        best_name=best.Name,
    ))
board = pd.DataFrame(rows).sort_values("best_score").reset_index(drop=True)

tft = float(p[p.Name == TFT].score.iloc[0])
grudger = float(p[p.Name == "k34r"].score.iloc[0])
alld = float(p[p.Name == "Defector"].score.iloc[0])
top = board.iloc[0]

note = "Pal et al.'s five strategies play in the field but are not listed here. When best memory is 2 or 3, the filled diamond marks memory-1."
if RES is not None:
    f = pd.concat([pd.read_csv(RES / f"{s}_summary.csv").set_index("Name")["rank"]
                   for s in ("standard", "noise1", "noise5")], axis=1).mean(axis=1).sort_values()
    assert len(f) == N
    place = int((f < f[top.best_name]).sum()) + 1
    nth = lambda n: "%d%s" % (n, "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th"))
    note += f"\nAmong all {N} players the top score is {f.iloc[0]:.1f} ({f.index[0]}), and {top.model}'s memory-{top.best_mem} places {nth(place)}."

setup()
ROW = 0.56
W, LEFT, RIGHT, HEAD, BOTTOM = 11.0, 4.35, 0.35, 1.72, 1.15
H = HEAD + ROW * (len(board) + 0.8) + BOTTOM
fig = plt.figure(figsize=(W, H))
topf = header(
    fig, 0.02,
    "LLM eval scoreboard across all tournaments (best version per model)",
    f"Composite score = equal average of mean rank out of {N} across no noise (100 tournaments over five lengths),\n"
    "1% noise (13 tournaments) and 5% noise (7). Lower is better, so a longer bar is a better score.",
    [("m1", INK2, "memory-1"), ("m2", INK2, "memory-2"), ("m3", INK2, "memory-3"),
     ("twin", INK2, "Grudger / Always Defect"), ("tft", GREY, "Tit for Tat")],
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
    if row.best_mem != 1:
        ax.plot([row.m1_score, row.best_score], [y, y], color="white", lw=2.0, alpha=0.8, zorder=4.2)
        diamonds(ax, [row.m1_score], [y], c, memory=1, s=42, zorder=5)
    diamonds(ax, [row.best_score], [y], c, memory=row.best_mem, s=62, zorder=6)
    ax.text(row.best_score - 4.5, y, f"{row.best_score:.1f}", ha="left", va="center", fontsize=10.2,
            color=INK, fontweight="bold" if i == 0 else "normal",
            bbox=dict(facecolor="white", edgecolor="none", pad=0.7), zorder=6.5)

    tr = ax.get_yaxis_transform()
    ax.annotate(f"{i + 1}", (0, y), xycoords=tr, xytext=(-LEFT * 72 + 14, 0), textcoords="offset points",
                ha="left", va="center", fontsize=11.0, fontweight="bold", color=MUTED, annotation_clip=False)
    ax.annotate(label(row.model), (0, y), xycoords=tr, xytext=(-LEFT * 72 + 44, 5.5), textcoords="offset points",
                ha="left", va="center", fontsize=10.8, fontweight="bold" if i == 0 else "semibold", color=INK,
                annotation_clip=False)
    sub = f"{plays_like(row.model)}, best is memory-{row.best_mem}"
    ax.annotate(sub, (0, y), xycoords=tr, xytext=(-LEFT * 72 + 44, -6.5), textcoords="offset points",
                ha="left", va="center", fontsize=9.0, color=MUTED, annotation_clip=False)

ax.set_xlim(N, -24)
ax.set_xticks([N, 250, 200, 150, 100, 50, 1])
ax.set_ylim(n + 0.45, -1.25)
ax.set_yticks(range(n), [""] * n)
bw(ax, y_grid=False)
ax.tick_params(axis="y", length=0); ax.tick_params(axis="x", labelsize=10.5)
ax.set_xlabel(f"Composite score out of {N} (1 = best)", fontsize=11.5, color=INK2, labelpad=8)
fig.text(0.02, 0.12 / H, note, fontsize=9.2, color=MUTED, va="bottom", linespacing=1.4)
fig.savefig(out, dpi=DPI)
print("ok", out, len(board), "models")
