"""One, two or three rounds of memory: for every model with all three strategies, its mean rank (out of the field size,
1 = best) as memory-1, memory-2 and memory-3, in three settings: no noise (mean over the five game lengths),
1% noise and 5% noise (63-turn games). One small panel per model, sorted by its best rank.
Colour is the setting here, and the no-noise line is the main one: its three ranks are written under the panel, below
the ticks. The two references belong to that line as well: the dotted line in its colour is the known strategy the
model's memory-1 answers play like (style.PLAYS_LIKE; none where no single strategy matches), and the dashed grey line
is Tit for Tat, both at their no-noise rank.
Usage: python3 llm_memory_steps.py data/new_ranks.csv out.png [--dpi=200]"""
import sys
import pandas as pd
from style import (setup, plt, INK, INK2, MUTED, GREY, TFT, SHORTNAME, EFFORT, header, bw, classic_of, plays_like,
                   twin_line, rank_text)

r = pd.read_csv(sys.argv[1]); out = sys.argv[2]
DPI = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--dpi=")), 200))
N = int(r.players.max())
# three settings, three hues (validate_palette.js --pairs all: passes; aqua and yellow are under 3:1 contrast, so the
# lines also differ in width and marker, and the key names them)
NO, N1, N5 = "#6250d6", "#1baf7a", "#eda100"
NO_TEXT = "#4a3aa7"   # the no-noise ranks under each panel: the line's violet, a step darker so the digits read well
SET = [("slen", "no noise, all lengths", NO), ("n1", "1% noise", N1), ("n5", "5% noise", N5)]
s = r.set_index(["setting", "model", "memory"]).mean_rank
models = [m for m, k in r.groupby("model").memory.nunique().items() if k == 3]
models.sort(key=lambda m: min(s[(k, m, mem)] for k, *_ in SET for mem in (1, 2, 3)))
tft = s[("slen", TFT, 1)]

setup()
nc = 4; nr = -(-len(models) // nc)
W, PH, GAP, BOTTOM = 11, 2.55, 1.3, 1.52
fig = plt.figure(figsize=(W, 4))
HEAD = 2.52   # title, two subtitle lines, the key and the first row of panel titles
H = HEAD + nr * PH + (nr - 1) * GAP + BOTTOM
fig.set_size_inches(W, H)
LEFT = 0.07
header(fig, LEFT, "The second round of memory does most of the work",
       f"Every model with memory-1, -2 and -3 strategies: its mean rank out of {N} with one, two and three rounds of memory.\n"
       "Numbers under each panel: its ranks without noise. The dotted and dashed lines are no-noise ranks too.",
       [("llm", NO, SET[0][1]), ("llm2", N1, SET[1][1]), ("llm2", N5, SET[2][1]),
        ("twin", NO, "the known strategy it plays like"), ("tft", GREY, "Tit for Tat")])
axes = fig.subplots(nr, nc, sharey=True, squeeze=False)
fig.subplots_adjust(left=LEFT, right=0.985, bottom=BOTTOM / H, top=1 - HEAD / H, wspace=0.1, hspace=GAP / PH)
for ax, m in zip(axes.ravel(), models):
    ax.axhline(tft, color=GREY, lw=1.3, ls=(0, (5, 3)), zorder=1)
    c = classic_of(m)   # the known strategy this model's memory-1 answers play like, at its no-noise rank
    if c and c != TFT:
        twin_line(ax, [0.6, 3.4], [s[("slen", c, 1)]] * 2, NO, lw=2.1, zorder=2)
    for key, lab, col in reversed(SET):   # the no-noise line last, on top
        v = [s[(key, m, mem)] for mem in (1, 2, 3)]
        main = key == "slen"
        ax.plot([1, 2, 3], v, color=col, lw=2.6 if main else 1.8, zorder=4 if main else 3, marker="D",
                ms=6.2 if main else 5.2, mfc=col if main else "white", mec="white" if main else col,
                mew=1.0 if main else 1.6, solid_capstyle="round")
    ax.text(0, 1.115, "%s\n(%s)" % (SHORTNAME.get(m, m), EFFORT[m]), transform=ax.transAxes, fontsize=10.5, color=INK,
            fontweight="bold", va="bottom", linespacing=1.25)
    ax.text(0, 1.035, plays_like(m), transform=ax.transAxes, fontsize=9.5, color=MUTED, va="bottom")
    ax.set_ylim(N + 8, -8); ax.set_yticks([1, 100, 200, N]); ax.set_xlim(0.6, 3.4)
    ax.set_xticks([1, 2, 3])
    bw(ax)
    ax.tick_params(labelsize=10.5)
    for mem in (1, 2, 3):   # the main line's ranks, under the ticks
        ax.annotate(rank_text(s[("slen", m, mem)]), (mem, 0), xycoords=ax.get_xaxis_transform(), xytext=(0, -24),
                    textcoords="offset points", ha="center", va="top", fontsize=10, color=NO_TEXT, fontweight="bold")
for ax in axes.ravel()[len(models):]:
    ax.set_visible(False)
fig.supylabel(f"Mean rank out of {N} (1 = best)", fontsize=12, color=INK2, x=0.012,
              y=(BOTTOM + (H - HEAD - BOTTOM) / 2) / H)
fig.supxlabel("Rounds of memory the strategy looks at", fontsize=12, color=INK2, y=(BOTTOM - 0.84) / H,
              x=(LEFT + 0.985) / 2)
fig.text(LEFT, 0.12 / H, "Caveat: memory-1 and -2 strategies pool two prompt wordings and memory-3 used one; "
         "Sonnet 5.5 (xhigh effort) used one wording\nfor memory-1 and another for memory-2 and -3. "
         "So part of a change between depths can come from the wording.",
         fontsize=9.5, color=MUTED, va="bottom", linespacing=1.4)
fig.savefig(out, dpi=DPI)
print("ok", out, models)
