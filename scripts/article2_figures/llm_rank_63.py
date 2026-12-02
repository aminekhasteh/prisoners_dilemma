"""Mean rank of Pal et al.'s five strategies in 63-turn games without noise (277 players, 20 tournaments). One row per
model, best first: the model (diamond), the classic it plays like (dotted ring, same colour) and Tit for Tat (dashed
line). The other players are not drawn. Claude Sonnet 4's Forgiver has no player in the field.
Usage: python3 llm_rank_63.py data/field_63.csv out.png [--dpi=200]"""
import sys
import pandas as pd
from style import setup, plt, INK, INK2, MUTED, LLMS, TFT, theme_bw, titles, classic_of, plays_like, dotted_ring

f = pd.read_csv(sys.argv[1]).set_index("Name").mean_rank; out = sys.argv[2]
DPI = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--dpi=")), 200))
N = len(f)
rk = lambda v: "%d" % int(v + 0.5)     # halves rounded up, as in the article's tables
rows = sorted(LLMS, key=lambda n: f[n])
setup()
fig, ax = plt.subplots(figsize=(10, 5.4))
fig.subplots_adjust(left=0.3, right=0.97, bottom=0.13, top=0.78)
ax.axvline(f[TFT], color=MUTED, lw=1.3, ls=(0, (4, 3)), zorder=1)
ax.text(f[TFT], -0.8, "Tit for Tat " + rk(f[TFT]), ha="center", va="center", fontsize=10, color=INK2,
        bbox=dict(facecolor="white", edgecolor="none", pad=1.5), zorder=3)
for i, n in enumerate(rows):
    col = LLMS[n][2]; c = classic_of(n)
    ax.scatter([f[n]], [i], s=130, marker="D", color=col, edgecolor="white", lw=1.4, zorder=4)
    ax.text(f[n], i - 0.3, rk(f[n]), ha="center", va="center", fontsize=11, color=INK, fontweight="bold")
    if c:
        dotted_ring(ax, f[c], i, 260, [col], lw=2.0, zorder=3)
        ax.text(f[c], i + 0.33, rk(f[c]), ha="center", va="center", fontsize=10.5, color=INK2, style="italic")
ax.set_xlim(-4, N + 4); ax.set_xticks([1, 50, 100, 150, 200, 250, N])
ax.set_ylim(len(rows) - 0.4, -1.1)
ax.set_yticks(range(len(rows)), ["%s\n%s" % (LLMS[n][0], plays_like(n)) for n in rows])
theme_bw(ax, minor_y=False, minor_x=False); ax.tick_params(axis="y", labelsize=10.5, labelcolor=INK)
ax.set_xlabel(f"Mean rank out of {N} (1 = best)", fontsize=12, color=INK2)
titles(fig, 0.02, 0.91, "In short games, the grudge-holder is the best chatbot",
       "63-turn games, no noise, 20 tournaments. Diamond (bold number): the chatbot.\n"
       "Dotted ring, same colour (italic number): the known strategy it plays like.", gap=0.02)
fig.savefig(out, dpi=DPI)
print("ok", out)
