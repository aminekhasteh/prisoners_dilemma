"""Mean rank of the five chatbot strategies of Pal et al. across settings (1 = best), all in one panel.
  noise:  63-turn games at 0, 1 and 5% noise (20, 13 and 7 tournaments)  -> llm_rank_noise.png
  length: no noise, games of 63, 77, 151, 156 and 308 turns (20 each)     -> llm_rank_by_length.png
Lengths are spaced evenly (they are the five fixed lengths of Axelrod's second tournament, not a scale).
With --m2 the lines are the memory-2 strategies ("LLM-m2: ...", hollow diamonds) in the 282-player field.

What is drawn, and nothing else: each chatbot as a solid line; the known strategy it plays like as a row of small dots
in the same colour, where the two are very similar (style.PLAYS_LIKE and style.very_similar: Grudger for GPT-4o,
Generous Tit for Tat for Llama, Win-Stay Lose-Shift for Gemini); Tit for Tat (k92r) as a thin dashed grey line.
Claude Sonnet 4's Forgiver has no player in the field and GPT-5 sits between two strategies, so they have no partner.
With --m2 the only partner left is Grudger, for GPT-4o: its memory-2 strategy still ranks with Grudger at every game
length, and no other memory-2 strategy stays within ten places of the strategy its memory-1 answers play like.
If a setting has fewer tournaments than planned, its tick says so.
Usage: python3 llm_rank_lines.py data/part1/ranks_by_setting.csv noise|length out.png [--m2] [--dpi=200]"""
import sys
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
import paths  # noqa: E402
paths.add_to_path(paths.SCRIPTS_SHARED_FIGURES)
from style import (setup, plt, INK2, GREY, LLMS, TFT, header, bw, classic_of, very_similar, PARTNER_LABEL, twin_line,  # noqa: E402
                   tft_line, diamonds, end_labels, rank_text)

r = pd.read_csv(sys.argv[1]); mode = sys.argv[2]; out = sys.argv[3]
DPI = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--dpi=")), 200))
M2 = "--m2" in sys.argv or sys.argv[1].endswith("_m2.csv")
N = int(r.players.max()) if "players" in r else (282 if M2 else 277)
player = (lambda n: n.replace("LLM: ", "LLM-m2: ")) if M2 else (lambda n: n)
# the known strategy drawn next to each chatbot: the one it plays like, if the two rank alike at every game length
by_length = r[r.condition == "standard"].set_index(["turns", "Name"]).mean_rank
at_lengths = lambda name: [by_length[(t, name)] for t in (63, 77, 151, 156, 308)]
PARTNER = {n: classic_of(n) for n in LLMS
           if classic_of(n) and very_similar(at_lengths(player(n)), at_lengths(classic_of(n)))}
if mode == "noise":
    r = r[r.turns == 63]
    keys = [("standard", 0.0), ("noise1", 0.01), ("noise5", 0.05)]
    sel = lambda c, n: r[(r.condition == c) & (r.noise == n)]
    ticks = ["No noise", "1% noise", "5% noise"]
    planned = [20, 13, 7]
    xlabel = "Chance that any single move gets flipped by accident"
    title = ("With noise, the lead of the memory-2 strategies shrinks" if M2
             else "Add a little noise, and the grudge falls apart")
    sub = f"Mean rank out of {N} players in 63-turn games: 20 tournaments with no noise, 13 at 1% and 7 at 5%."
else:
    r = r[r.condition == "standard"]
    keys = [("standard", t) for t in (63, 77, 151, 156, 308)]
    sel = lambda c, t: r[r.turns == t]
    ticks = ["63", "77", "151", "156", "308"]
    planned = [20] * 5
    xlabel = "Game length (turns per match)"
    title = ("With two rounds of memory, GPT-5 and Claude lead at every length" if M2
             else "In longer games, the forgivers climb and the grudge slides")
    sub = f"Mean rank out of {N} players, no noise: 20 tournaments at each of the five game lengths."
value = lambda name: [float(sel(*k).set_index("Name").loc[name, "mean_rank"]) for k in keys]
counts = [int(sel(*k).tournaments.max()) for k in keys]
ticks = [t if c >= p else f"{t}\n({c} of {p} tournaments)" for t, c, p in zip(ticks, counts, planned)]

setup()
fig, ax = plt.subplots(figsize=(10, 6.1))
top = header(fig, 0.085, title, sub, [("llm2" if M2 else "llm", INK2, "chatbot (memory-2)" if M2 else "chatbot"),
                                      ("twin", INK2, "the known strategy it plays like, in the same colour"),
                                      ("tft", GREY, "Tit for Tat")])
fig.subplots_adjust(left=0.085, right=0.70, bottom=0.125, top=top)
xs = list(range(len(keys)))
ax.set_xlim(-0.28, xs[-1] + 0.13)
tft = value(TFT)
tft_line(ax, xs, tft, zorder=2)
labels = [dict(y=tft[-1], name="Tit for Tat", value=rank_text(tft[-1]), kind="tft", color=GREY, ink=INK2)]
worst = max(tft)
for name, (short, _, col) in LLMS.items():
    v = value(player(name))
    ax.plot(xs, v, color=col, lw=2.4, zorder=3, solid_capstyle="round")
    diamonds(ax, xs, v, col, memory=2 if M2 else 1)
    labels.append(dict(y=v[-1], name=short, value=rank_text(v[-1]), kind="line", color=col, bold=True))
    worst = max(worst, max(v))
    if name in PARTNER:   # over its chatbot's line and under its diamonds, so it shows where the two run together
        p = value(PARTNER[name])
        twin_line(ax, xs, p, col, zorder=3.5)
        labels.append(dict(y=p[-1], name=PARTNER_LABEL[PARTNER[name]], value=rank_text(p[-1]), kind="twin", color=col,
                           ink=INK2))
        worst = max(worst, max(p))

lo = max(150, worst + 15)   # the axis ends a little below the lowest line
ax.set_ylim(lo, 1); ax.set_yticks([1] + list(range(50, int(lo) + 1, 50)))
ax.set_xticks(xs, ticks)
ax.set_xlabel(xlabel, fontsize=12, color=INK2, labelpad=8)
ax.set_ylabel(f"Mean rank out of {N} (1 = best)", fontsize=12, color=INK2)
bw(ax)
ax.tick_params(labelsize=11.5)
end_labels(ax, xs[-1], labels)
fig.savefig(out, dpi=DPI)
print("ok", out, counts)
