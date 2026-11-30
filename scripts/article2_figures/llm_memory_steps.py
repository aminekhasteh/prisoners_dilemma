"""One, two or three rounds of memory: for every model with all three strategies, its mean rank (out of the field size,
1 = best) as memory-1, memory-2 and memory-3, in three settings: no noise (mean over the five game lengths),
1% noise and 5% noise (63-turn games). One small panel per model, sorted by its best rank; the dotted lines are Tit for
Tat in each setting.
Usage: python3 llm_memory_steps.py data/new_ranks.csv out.png [--dpi=200]"""
import sys
import pandas as pd
from matplotlib.lines import Line2D
from style import effort_note, setup, plt, INK, INK2, MUTED, LINE, GRID, TFT, LLMS, titles

r = pd.read_csv(sys.argv[1]); out = sys.argv[2]
DPI = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--dpi=")), 200))
N = int(r.players.max())
# three settings, three hues (validate_palette.js --pairs all: passes; aqua and yellow are under 3:1 contrast, so the
# lines also differ in width and dash, and the legend names them)
NO, N1, N5 = "#6250d6", "#1baf7a", "#eda100"
SET = [("slen", "no noise (all lengths)", NO, "-"), ("n1", "1% noise", N1, "-"), ("n5", "5% noise", N5, (0, (3, 2)))]
NAMES = {"Claude Sonnet 5.5 (effort xhigh)": "Sonnet 5.5\n(xhigh thinking)", "Llama 3.3 70B (2026 rerun)": "Llama 3.3 70B",
         "Claude Opus 5.5": "Opus 5.5", "Claude Haiku 5.5": "Haiku 5.5", "Claude Sonnet 5.5": "Sonnet 5.5\n(default effort)"}
s = r.set_index(["setting", "model", "memory"]).mean_rank
models = [m for m, k in r.groupby("model").memory.nunique().items() if k == 3]
models.sort(key=lambda m: min(s[(k, m, mem)] for k, *_ in SET for mem in (1, 2, 3)))
tft = [s[(k, TFT, 1)] for k, *_ in SET]
rk = lambda v: "%d" % int(v + 0.5)

setup()
nc = 4; nr = -(-len(models) // nc)
FOOTNOTE = ("Caveat: memory-1 and memory-2 strategies pool two prompt wordings; memory-3 used one. Sonnet 5.5 (xhigh thinking) "
            "used one wording at each depth, but not the same one for memory-1 as for memory-2 and -3. So part of a change "
            "between depths can come from the wording rather than the extra memory. " + effort_note(10 ** 6))
import textwrap
FOOTNOTE = textwrap.fill(FOOTNOTE, 132)
NL = FOOTNOTE.count("\n") + 1
HH = 3.25 * nr + 1.9 + 0.19 * NL
fig, axes = plt.subplots(nr, nc, figsize=(11, HH), sharex=True, sharey=True, squeeze=False)
fig.subplots_adjust(left=0.07, right=0.98, bottom=(0.45 + 0.19 * NL) / HH, top=1 - 1.75 / HH, wspace=0.12, hspace=0.38)
for ax, m in zip(axes.ravel(), models):
    # Tit for Tat: one dashed line per setting, in that setting's colour (69th to 80th, so they sit close together)
    for (key, _, col, _), t in zip(SET, tft):
        ax.axhline(t, color=col, lw=1.5, ls=(0, (1.5, 1.5)), zorder=1)
    vals = [s[(k, m, mem)] for k, *_ in SET for mem in (1, 2, 3)]
    if min(vals) > max(tft) + 40:   # name the lines only where no data is near them
        ax.text(3.28, min(tft) - 5, "Tit for Tat", ha="right", va="bottom", fontsize=9, color=INK2, zorder=4)
    for key, lab, col, ls in SET:
        v = [s[(key, m, mem)] for mem in (1, 2, 3)]
        ax.plot([1, 2, 3], v, color=col, lw=2.4 if key == "slen" else 1.9, ls=ls, zorder=3, marker="D",
                ms=6 if key == "slen" else 5, mfc=col if key == "slen" else "white", mec=col, mew=1.6)
    a, b = s[("slen", m, 1)], s[("slen", m, 3)]
    ax.set_title("%s → %s" % (rk(a), rk(b)), fontsize=9, color=MUTED, loc="right", pad=6)
    ax.set_title(NAMES.get(m, m), fontsize=10.5, color=INK, fontweight="bold", loc="left", pad=6)
    ax.set_ylim(N + 8, -8); ax.set_yticks([1, 100, 200, N]); ax.set_xlim(0.7, 3.3)
    ax.set_xticks([1, 2, 3], ["m1", "m2", "m3"])
    ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"): ax.spines[sp].set_color(LINE)
    ax.tick_params(colors=MUTED, labelsize=10)
for ax in axes.ravel()[len(models):]:
    ax.set_visible(False)
fig.supylabel(f"Mean rank out of {N} (1 = best)", fontsize=11.5, color=INK2, x=0.01)
key = [Line2D([], [], color=NO, lw=2.4, marker="D", ms=6, label="no noise, all lengths (its rank m1 → m3 is top right)"),
       Line2D([], [], color=N1, lw=1.9, marker="D", ms=5, mfc="white", mew=1.6, label="1% noise"),
       Line2D([], [], color=N5, lw=1.9, ls=(0, (3, 2)), marker="D", ms=5, mfc="white", mew=1.6, label="5% noise"),
       Line2D([], [], color=INK2, lw=1.5, ls=(0, (1.5, 1.5)), label="Tit for Tat (dotted, same colour per setting)")]
H = HH
fig.legend(handles=key, loc="upper left", bbox_to_anchor=(0.06, 1 - 0.98 / H), ncol=4, frameon=False, fontsize=10,
           handletextpad=0.4, columnspacing=1.5)
titles(fig, 0.07, 1 - 0.42 / H, "The second round of memory does most of the work",
       f"Every model with memory-1, -2 and -3 strategies, ranked in the {N}-player field. m1, m2, m3 = how many past rounds it looks at.",
       gap=0.06 / H)
fig.text(0.07, 0.1 / H, FOOTNOTE, fontsize=9, color=MUTED, va="bottom", linespacing=1.4)
fig.savefig(out, dpi=DPI)
print("ok", out, models)
