"""Memory-1 vs memory-2: one row per model, its rank (out of the field size) when it remembers only the last round
(filled diamond) and the last two rounds (hollow diamond), joined by a bar; where the two are less than five places
apart, the filled diamond is drawn small inside the hollow one, which would hide it. Each rank is written above its
diamond, the memory-2 one in bold; two numbers that would collide are nudged apart. One panel per setting found in
data/m2_ranks.csv, in this order: 63 turns; mean over the five lengths; 1% noise; 5% noise. Rows are in the order of
the memory-2 ranks at 63 turns, as in the article's table.
The dotted ring in a row's colour is the known strategy the model's memory-1 answers play like (style.PLAYS_LIKE; none
for Forgiver, which has no player in the field, or for GPT-5, which sits between two). The dashed grey line is
Tit for Tat in the same field.
Usage: python3 llm_m1_vs_m2.py data/part1/m2_ranks.csv out.png [--dpi=200]"""
import sys
import pandas as pd
from matplotlib.patheffects import withStroke
from style import (setup, plt, INK, INK2, MUTED, GREY, LLMS, TFT, header, bw, classic_of, plays_like, twin_ring, diamonds,
                   rank_text, number_spots)

r = pd.read_csv(sys.argv[1]); out = sys.argv[2]
DPI = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--dpi=")), 200))
SETTINGS = [("s63", "63 turns, no noise"), ("slen", "All lengths, no noise"),
            ("n1", "63 turns, 1% noise"), ("n5", "63 turns, 5% noise")]
SETTINGS = [(k, t) for k, t in SETTINGS if (r.setting == k).any()]
N = int(r.players.max()) if "players" in r else 282
first = r[r.setting == SETTINGS[0][0]].set_index(["model", "memory"]).mean_rank
MODELS = sorted(LLMS, key=lambda m: first[(m, 2)])
HALO = [withStroke(linewidth=2.8, foreground="white")]   # keeps a number readable where a line runs behind it
TIE = 5      # ranks: closer than this, the hollow diamond covers the filled one, so a small one is drawn inside it
APART = 25   # ranks: two numbers closer than this are nudged apart, so they never overlap

setup()
n = len(SETTINGS)
nr = 1 if n <= 2 else 2; nc = -(-n // nr)          # 2 x 2 for four panels, so it still reads on a phone
W, H = 10, 2.05 + 3.45 * nr
fig, axes = plt.subplots(nr, nc, figsize=(W, H), sharey=True, sharex=True, squeeze=False)
top = header(fig, 0.02, "Give the chatbots a second round of memory, and some jump to the top",
             f"Mean rank out of {N} players: Knight et al.'s 272 strategies plus the five chatbots of Pal et al., each with one\n"
             "round of memory and with two.",
             [("m1", INK2, "memory-1: sees the last round"), ("m2", INK2, "memory-2: sees the last two rounds"),
              ("ring", INK2, "the known strategy it plays like")], pad=0.52)
LEFT = 0.228
fig.subplots_adjust(left=LEFT, right=0.975, bottom=0.82 / H, top=top, wspace=0.07, hspace=0.26)
axes = axes.ravel()
for ax in axes[n:]: ax.set_visible(False)
for ax, (key, head) in zip(axes, SETTINGS):
    s = r[r.setting == key].set_index(["model", "memory"]).mean_rank
    t = s.get((TFT, 1))
    if t is not None:
        ax.axvline(t, color=GREY, lw=1.3, ls=(0, (5, 3)), zorder=1)
        ax.text(t, -0.78, "Tit for Tat " + rank_text(t), ha="center", va="center", fontsize=9.5, color=INK2,
                bbox=dict(facecolor="white", edgecolor="none", pad=1.5), zorder=3)
    for i, m in enumerate(MODELS):
        col = LLMS[m][2]; a, b = s.get((m, 1)), s.get((m, 2))
        c = classic_of(m)   # the known strategy this chatbot plays like, ringed in its colour, behind the diamonds
        if c and s.get((c, 1)) is not None:
            twin_ring(ax, s[(c, 1)], i, col, s=230, lw=1.5, zorder=3)
        ax.plot([a, b], [i, i], color=col, alpha=0.45, lw=2.6, zorder=2, solid_capstyle="round")
        diamonds(ax, [a], [i], col, memory=1, s=80, zorder=4)
        diamonds(ax, [b], [i], col, memory=2, s=80, zorder=5)
        if abs(a - b) < TIE:
            ax.scatter([a], [i], s=18, marker="D", color=col, lw=0, zorder=6)
        xa, xb = number_spots(a, b, APART, 1, N)   # side by side, in the order of their diamonds
        ax.annotate(rank_text(a), (xa, i), xytext=(0, 9), textcoords="offset points", ha="center", va="bottom",
                    fontsize=9.5, color=INK2, path_effects=HALO, zorder=10)
        ax.annotate(rank_text(b), (xb, i), xytext=(0, 9), textcoords="offset points", ha="center", va="bottom",
                    fontsize=9.5, color=INK, fontweight="bold", path_effects=HALO, zorder=10)
    ax.set_xlim(-14, N + 14); ax.set_xticks([1, 100, 200, N])
    ax.set_ylim(len(MODELS) - 0.45, -1.1); ax.set_yticks(range(len(MODELS)), [""] * len(MODELS))
    ax.set_title(head, fontsize=12, color=INK, fontweight="bold", loc="left", pad=7)
    ax.set_title("%d tournaments" % r[r.setting == key].tournaments.max(), fontsize=10, color=MUTED, loc="right", pad=7)
    bw(ax)
    ax.tick_params(axis="y", length=0); ax.tick_params(axis="x", labelsize=11)
for ax in axes[:n]:
    if ax.get_subplotspec().colspan.start: continue
    for i, m in enumerate(MODELS):   # the model's name and, smaller, what its memory-1 answers play like
        tr = ax.get_yaxis_transform()
        ax.annotate(LLMS[m][0], (0, i), xycoords=tr, xytext=(-9, 2), textcoords="offset points", ha="right", va="bottom",
                    fontsize=11.5, color=INK, fontweight="bold", annotation_clip=False)
        ax.annotate(plays_like(m), (0, i), xycoords=tr, xytext=(-9, -3), textcoords="offset points", ha="right", va="top",
                    fontsize=10, color=MUTED, annotation_clip=False)
fig.supxlabel(f"Mean rank out of {N} (1 = best)", fontsize=12, color=INK2, y=0.18 / H, x=(LEFT + 0.975) / 2)
fig.savefig(out, dpi=DPI)
print("ok", out, [k for k, _ in SETTINGS])
