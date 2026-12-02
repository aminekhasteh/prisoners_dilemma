"""Mean rank of the five LLM strategies (out of the field size, 1 = best) across settings, one line per model, with Tit for Tat
(k92r) as a dashed grey reference.
  noise:  63-turn games at 0, 1 and 5% noise (20, 13 and 7 tournaments)  -> llm_rank_noise.png
  length: no noise, games of 63, 77, 151, 156 and 308 turns (20 each)     -> llm_rank_by_length.png
Lengths are spaced evenly (they are the five fixed lengths of Axelrod's second tournament, not a scale).
If a setting has fewer tournaments than planned, the x label says so.
With --m2 it draws the memory-2 players ("LLM-m2: ...") as the main lines,
with hollow diamonds, and the memory-1 players as thin faded lines behind them for reference.
Every chart also draws, as a dotted line in its chatbot's colour, the classic strategy each chatbot plays like (style.PLAYS_LIKE):
GTFT for Llama, Grudger (GRIM, James W Friedman's 1980 entry) for GPT-4o, WSLS for GPT-5 and Gemini
(its dots take turns between their two colours), each once.
Claude Sonnet 4 plays Forgiver, which has no player in the field. Tit for Tat stays the main (dashed) reference.
Usage: python3 llm_rank_lines.py data/ranks_by_setting.csv noise|length out.png [--m2] [--theme=plain] [--dpi=200]"""
import sys
import pandas as pd
from style import setup, plt, INK, INK2, MUTED, LINE, LLMS, TFT, axes_style, theme_bw, titles, classic_of, CLASSIC_PLAYER, color_of, dotted_line, swatch

r = pd.read_csv(sys.argv[1]); mode = sys.argv[2]; out = sys.argv[3]
DPI = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--dpi=")), 200))
M2 = "--m2" in sys.argv or sys.argv[1].endswith("_m2.csv")
N = int(r.players.max()) if "players" in r else (282 if M2 else 277)
if mode == "noise":
    r = r[r.turns == 63]
    keys = [("standard", 0.0), ("noise1", 0.01), ("noise5", 0.05)]
    sel = lambda c, n: r[(r.condition == c) & (r.noise == n)]
    ticks = ["No noise", "1% noise", "5% noise"]
    planned = [20, 13, 7]
    xlabel = "Chance that any single move gets flipped (63-turn games)"
    title = "Add a little noise, and the grudge falls apart"
    sub = (f"Mean rank out of {N} (1 = best) in 63-turn games: 20 tournaments without noise, 13 at 1% and 7 at 5%.\n"
           "One line per chatbot strategy. Dashed grey = Tit for Tat.")
else:
    r = r[r.condition == "standard"]
    keys = [("standard", t) for t in (63, 77, 151, 156, 308)]
    sel = lambda c, t: r[r.turns == t]
    ticks = ["63", "77", "151", "156", "308"]
    planned = [20] * 5
    xlabel = "Game length (turns per match), no noise"
    title = "In longer games, the forgivers climb and the grudge slides"
    sub = (f"Mean rank out of {N} (1 = best) over 20 tournaments at each of the five game lengths, no noise.\n"
           "One line per chatbot strategy. Dashed grey = Tit for Tat.")

# the classics the five chatbots play like, each drawn once (Forgiver has no player in the field)
CLASSICS = []
for n in LLMS:
    c = classic_of(n)
    if c and c != TFT and c not in CLASSICS:
        CLASSICS.append(c)
PLAYER_LABEL = {p: lab for lab, p in CLASSIC_PLAYER.items()}
if M2:
    title = {"noise": "With noise, the lead of the memory-2 strategies shrinks",
             "length": "With two rounds of memory, GPT-5 and Claude lead at every length"}[mode]
    sub = sub.replace("One line per chatbot strategy.", "Bold lines: memory-2 strategies (hollow diamonds); faded: memory-1.")
PAIRS = {c: [color_of(n) for n in LLMS if classic_of(n) == c] for c in CLASSICS}
who = {c: [LLMS[n][0].replace(" 3.3 70B", "").replace(" 2.5 Pro", "") for n in LLMS if classic_of(n) == c] for c in CLASSICS}
sub = sub.replace("Dashed grey = Tit for Tat.", "Dashed grey = Tit for Tat.\nDotted, same colour = the classic each chatbot plays like (chatbots in brackets); "
                  "Claude's Forgiver has no match.")
setup()
fig, ax = plt.subplots(figsize=(10.8, 6.6))
fig.subplots_adjust(left=0.09, right=0.725, bottom=0.12, top=0.83 - 0.035 * sub.count("\n") + 0.035)   # room for a third subtitle line
xs = list(range(len(keys)))
series = {}
m2 = lambda n: n.replace("LLM: ", "LLM-m2: ")
REFS = [TFT] + CLASSICS
for name in list(LLMS) + REFS + ([m2(n) for n in LLMS] if M2 else []):
    series[name] = [float(sel(*k).set_index("Name").loc[name, "mean_rank"]) for k in keys]
counts = [int(sel(*k).tournaments.max()) for k in keys]
ticks = [t if c >= p else f"{t}\n({c} of {p} tournaments)" for t, c, p in zip(ticks, counts, planned)]

ax.plot(xs, series[TFT], color=MUTED, lw=1.6, ls=(0, (4, 3)), zorder=2)
for c in CLASSICS:   # on top: Grudger sits right on GPT-4o's line
    dotted_line(ax, xs, series[c], PAIRS[c], zorder=5)
for name, (short, _, col) in LLMS.items():
    if M2:   # memory-1 faded behind, memory-2 in front with hollow diamonds
        ax.plot(xs, series[name], color=col, lw=1.4, alpha=0.35, zorder=2, solid_capstyle="round")
        ax.scatter(xs, series[name], s=40, marker="D", color=col, alpha=0.35, lw=0, zorder=2)
        ax.plot(xs, series[m2(name)], color=col, lw=2.2, zorder=3, solid_capstyle="round")
        ax.scatter(xs, series[m2(name)], s=90, marker="D", facecolor="white", edgecolor=col, lw=2.0, zorder=4)
    else:
        ax.plot(xs, series[name], color=col, lw=2.2, zorder=3, solid_capstyle="round")
        ax.scatter(xs, series[name], s=90, marker="D", color=col, edgecolor="white", lw=1.4, zorder=4)
LAB = {**({n: n for n in LLMS} if not M2 else {n: m2(n) for n in LLMS}), **{r: r for r in REFS}}
REFNAME = {TFT: "Tit for Tat", **{c: "%s (%s)" % (PLAYER_LABEL[c].replace(" (GRIM)", ""), ", ".join(who[c])) for c in CLASSICS}}

def rk(v):
    """Rank as a whole number, halves rounded up (100.5 -> 101), as in the article's tables."""
    return "%d" % int(v + 0.5)


GAP = 11   # rank units between label centres, so no two labels overlap


def spread(vals):
    """Label positions for values sorted top to bottom, pushed down until GAP apart."""
    placed = []
    for y in vals:
        placed.append(max(y, placed[-1] + GAP) if placed else y)
    return placed


PX = (xs[-1] + 0.47) / (10.8 * (0.725 - 0.09))   # x units per inch; the two x margins set below add up to 0.47
X0 = xs[-1] + max(0.24 * PX, 0.12 + 0.1 * PX)   # clear of the panel border
X_SW = (X0, X0 + 0.38 * PX); X_TXT = X0 + 0.46 * PX   # line sample, then the label
ends = sorted([(series[LAB[n]][-1], n) for n in list(LLMS) + REFS])
for (y, n), y_lab in zip(ends, spread([e[0] for e in ends])):
    short = REFNAME[n] if n in REFNAME else LLMS[n][0]
    ax.annotate(f"{short}, {rk(y)}", (xs[-1], y), xytext=(X_TXT, y_lab), textcoords="data",
                ha="left", va="center", fontsize=11, color=INK2 if n in REFNAME else INK,
                fontweight="normal" if n in REFNAME else "bold", annotation_clip=False,
                )
    if abs(y_lab - y) > 2:
        ax.annotate("", (xs[-1], y), xytext=(X_SW[0], y_lab), annotation_clip=False,
                    arrowprops=dict(arrowstyle="-", color=LINE, lw=0.8, shrinkA=0, shrinkB=6))
    kind = "dashed" if n == TFT else "dotted" if n in PAIRS else "solid"
    swatch(ax, *X_SW, y_lab, kind, [MUTED] if n == TFT else PAIRS.get(n) or [LLMS[n][2]])
# start values, small and muted, so the first column can be read without the table
starts = sorted([(series[LAB[n]][0], n) for n in LLMS])
for (y, n), y_lab in zip(starts, spread([s_[0] for s_ in starts])):
    ax.text(xs[0] - 0.09, y_lab, rk(y), ha="right", va="center", fontsize=9.5, color=MUTED)

lo = max(200, max(max(v) for v in series.values()) + 8)
ax.set_ylim(lo, 1); ax.set_yticks([1, 50, 100, 150, 200] + ([250] if lo > 250 else []))
ax.set_xlim(-0.35, xs[-1] + 0.12); ax.set_xticks(xs, ticks)
ax.set_xlabel(xlabel, fontsize=12, color=INK2)
ax.set_ylabel(f"Mean rank out of {N} (1 = best)", fontsize=12, color=INK2)
if "--theme=plain" not in sys.argv:   # ggplot2 theme_bw: Amin's rule for all plots (2026-12-02)
    theme_bw(ax, minor_x=False)
else:
    axes_style(ax); ax.grid(axis="x", visible=False)
titles(fig, 0.09, 0.925, title, sub)
fig.savefig(out, dpi=DPI)
print("ok", out, counts)
