"""Where the five chatbot strategies land among all 277 players: 63-turn games, no noise, 20 tournaments.
One point per player: its mean rank (x, 1 = best) and its mean score per turn (y, the median over repetitions,
which is what the ranking uses). The field is grey. Each chatbot is a diamond in its own colour; the known strategy it
plays like (style.PLAYS_LIKE) is a dotted ring in the same colour; Tit for Tat (k92r) is a short dashed grey line.
Each chatbot has one label: its name and rank, and under it the strategy it plays like with that strategy's rank.
Two chatbots less than two places apart (GPT-5 and Gemini) share one diamond, half each, so neither hides the other.
Usage: python3 llm_rank_63.py data/part1/field_63.csv out.png [--dpi=200]"""
import sys
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
import paths  # noqa: E402
paths.add_to_path(paths.SCRIPTS_SHARED_FIGURES)
from style import (setup, plt, INK, INK2, MUTED, FIELD, GREY, LLMS, TFT, header, bw, classic_of, plays_like, PARTNER_LABEL,  # noqa: E402
                   twin_ring)

f = pd.read_csv(sys.argv[1]).set_index("Name"); out = sys.argv[2]
DPI = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--dpi=")), 200))
N = len(f)
# label anchors in data units (rank, score), placed by hand in the two empty corners: below the curve on the left,
# above it on the right. Third value: where the leader leaves the label.
POS = {"LLM: GPT-4o": (9, 2.495, (40, 2.535)), "LLM: Llama 3.3 70B": (72, 2.365, (82, 2.405)),
       "LLM: Claude Sonnet 4": (172, 2.815, (170.5, 2.812)), "LLM: GPT-5": (172, 2.675, (170.5, 2.672)),
       "LLM: Gemini 2.5 Pro": (172, 2.535, (170.5, 2.545))}
FULL = {"between WSLS and Forgiver": "between Win-Stay Lose-Shift and Forgiver"}   # there is room to spell it out here
SIZE = 105   # a diamond's area, in points squared


def nth(v):
    """Rank as an ordinal (53rd, 64th), halves rounded up as in the article's tables."""
    n = int(v + 0.5)
    return "%d%s" % (n, "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th"))


setup()
fig, ax = plt.subplots(figsize=(10, 6.2))
top = header(fig, 0.085, "In short games, the grudge-holder is the best chatbot",
             f"63-turn games, no noise: each point is one of {N} players, averaged over 20 tournaments.",
             [("m1", INK2, "chatbot"), ("ring", INK2, "the known strategy it plays like, in the same colour"),
              ("dot", FIELD, "the other %d strategies" % (f.llm == 0).sum())])
fig.subplots_adjust(left=0.085, right=0.975, bottom=0.115, top=top)
ax.set_xlim(-5, N + 5); ax.set_ylim(1.72, 2.90)
field = f[f.llm == 0]
ax.scatter(field.mean_rank, field.mean_score, s=13, color=FIELD, lw=0, zorder=2)
renderer = fig.canvas.get_renderer()


def label(x, y, name, rank, sub):
    """A chatbot's label: its name in bold, its rank after it, and what it plays like underneath."""
    t = ax.text(x, y, name, ha="left", va="baseline", fontsize=11.5, fontweight="bold", color=INK, zorder=6)
    right = ax.transData.inverted().transform((t.get_window_extent(renderer).x1, 0))[0]
    ax.annotate(rank, (right, y), xytext=(5, 0), textcoords="offset points", ha="left", va="baseline", fontsize=11.5,
                color=MUTED, zorder=6)
    ax.annotate(sub, (x, y), xytext=(0, -15), textcoords="offset points", ha="left", va="baseline", fontsize=10.5,
                color=INK2, zorder=6)


t = f.loc[TFT]   # Tit for Tat: a short dashed grey line through its point
ax.plot([t.mean_rank] * 2, [t.mean_score - 0.075, t.mean_score + 0.125], color=GREY, lw=1.4, ls=(0, (5, 3)), zorder=3)
ax.text(t.mean_rank + 2.2, t.mean_score + 0.105, "Tit for Tat %s" % nth(t.mean_rank), ha="left", va="center", fontsize=10.5,
        color=INK2, zorder=6)
order = sorted(LLMS, key=lambda n: f.loc[n].mean_rank)
SHARED = {}   # chatbot -> (the chatbot it shares a diamond with, does it take the left half?)
for a, b in zip(order, order[1:]):
    if f.loc[b].mean_rank - f.loc[a].mean_rank < 2 and a not in SHARED:
        SHARED[a] = (b, True); SHARED[b] = (a, False)
for name, (short, _, col) in LLMS.items():
    p = f.loc[name]; c = classic_of(name)
    if c:   # the known strategy it plays like, ringed in the chatbot's colour, behind the diamonds
        q = f.loc[c]
        twin_ring(ax, q.mean_rank, q.mean_score, col, s=290, lw=1.6, zorder=3.5)
        sub = "plays like %s, %s" % (PARTNER_LABEL[c], nth(q.mean_rank))
    else:
        sub = FULL.get(plays_like(name), plays_like(name) + " (not in the field)")
    x, y = p.mean_rank, p.mean_score
    if name in SHARED:
        other, left = SHARED[name]
        x, y = (x + f.loc[other].mean_rank) / 2, (y + f.loc[other].mean_score) / 2
        if left:   # the better-ranked of the two takes the left half
            ax.plot([x], [y], marker="D", ms=SIZE ** 0.5, fillstyle="left", mfc=col, mfcalt=LLMS[other][2], mec="white",
                    mew=1.5, ls="", zorder=4)
    else:
        ax.scatter([x], [y], s=SIZE, marker="D", color=col, edgecolor="white", lw=1.5, zorder=4)
    lx, ly, start = POS[name]
    label(lx, ly, short, nth(p.mean_rank), sub)
    ax.annotate("", (x, y), xytext=start, textcoords="data", zorder=3,
                arrowprops=dict(arrowstyle="-", color="#9d9c97", lw=0.8, shrinkA=0, shrinkB=8))
best = f.iloc[0]
ax.annotate(f"{best.name}, 1st", (best.mean_rank, best.mean_score), xytext=(9, 3), textcoords="offset points",
            ha="left", va="center", fontsize=10.5, color=INK2)
ax.set_xticks([1, 50, 100, 150, 200, 250, N])
ax.set_xlabel(f"Mean rank out of {N} (1 = best)", fontsize=12, color=INK2, labelpad=7)
ax.set_ylabel("Mean score per turn", fontsize=12, color=INK2)
bw(ax); ax.tick_params(labelsize=11.5)
fig.savefig(out, dpi=DPI)
print("ok", out)
