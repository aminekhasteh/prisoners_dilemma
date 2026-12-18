"""The newer models' mean rank (out of the field size, 1 = best) across settings, all in one panel, in the same layout
as llm_rank_lines.py.
  noise:  63-turn games at 0, 1 and 5% noise (20, 13 and 7 tournaments)  -> new_llm_rank_noise.png
  length: no noise, games of 63, 77, 151, 156 and 308 turns (20 each)     -> new_llm_rank_by_length.png
Lines: the memory-2 strategies of GPT-6.3 Astra (navy) and Claude Opus 5.5 (ink) in bold, each with its memory-3
strategy as a thinner line (hollow diamonds with a dot); Claude Fable 5.2's memory-2 strategy (purple, bold); the memory-2 strategies (hollow diamonds) of GPT-6.1 Sol and
GPT-6.1 Terra in their own colours; and Claude
Haiku 5.5's memory-1 strategy (filled diamonds), the pure GRIM the article follows. Tit for Tat (k92r) is the thin
dashed grey line. Pal et al.'s strategies (GPT-5 and Claude Sonnet 4 had lines until 17 Dec 2026) are still in the
field but not drawn (Amin: they were covered in the previous post).
A known strategy is drawn, as a row of small dots in its chatbot's colour, only where the two are very similar
(style.PLAYS_LIKE and style.very_similar). That leaves Grudger, for Haiku: Terra's memory-2 strategy is up to 27
places from Grudger, GPT-6.3 Astra's known strategy is Tit for Tat, which is drawn anyway, and the other models on
this chart have no single known strategy they play like. The test needs all five game lengths; while the longer
games of a field are still running, the pair that passed in the 307-player field (Haiku and Grudger) is kept.
A note names every model that has no line here (llm_new_rank.py shows them all); it is checked against the data, as is
what the titles claim. Two of those models, Claude Sonnet 5.5 (high effort) and GPT-6 Luna, mostly defect and stay
below 240th in every setting.
Usage: python3 llm_new_rank_lines.py data/new_ranks.csv noise|length out.png [--dpi=200]"""
import sys
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
import paths  # noqa: E402
paths.add_to_path(paths.SCRIPTS_SHARED_FIGURES)
from style import (label, label_short, setup, plt, INK, INK2, MUTED, GREY, TFT, header, bw, classic_of, very_similar,  # noqa: E402
                   PARTNER_LABEL, color_of, twin_line, tft_line, diamonds, end_labels, rank_text)

r = pd.read_csv(sys.argv[1]); mode = sys.argv[2]; out = sys.argv[3]
DPI = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--dpi=")), 200))
N = int(r.players.max())
s = r.set_index(["setting", "model", "memory"]).mean_rank
HERO, ASTRA, FABLE = "Claude Opus 5.5", "GPT-6.3 Astra", "Claude Fable 5.2"
HEROES = (ASTRA, HERO, FABLE)   # the models both titles are about: memory-2 in bold, memory-3 thinner (Fable: memory-2 only,
# as its strategies rank within a few places of Opus 5.5's and a second pair of lines would hide them)
# (model as in the data, memory, label, colour, line width)
SERIES = [(ASTRA, 2, label_short(ASTRA) + ", m2", color_of(ASTRA), 3.2),
          (ASTRA, 3, label_short(ASTRA) + ", m3", color_of(ASTRA), 1.7),
          (HERO, 2, label_short(HERO) + ", m2", INK, 3.2),
          (HERO, 3, label_short(HERO) + ", m3", INK, 1.7),
          (FABLE, 2, label_short(FABLE) + ", m2", color_of(FABLE), 3.2),
          ("GPT-6.1 Sol", 2, label_short("GPT-6.1 Sol") + ", m2", color_of("GPT-6.1 Sol"), 2.0),
          ("GPT-6.1 Terra", 2, label_short("GPT-6.1 Terra") + ", m2", color_of("GPT-6.1 Terra"), 2.0),
          ("Claude Haiku 5.5", 1, label_short("Claude Haiku 5.5") + ", m1", color_of("Claude Haiku 5.5"), 2.0)]
LENGTHS = ["s63", "s77", "s151", "s156", "s308"]
at_lengths = lambda model, mem: [s[(k, model, mem)] for k in LENGTHS]
# the known strategy drawn next to a line: the one the model plays like, if the two rank alike at every game length
# (Tit for Tat is on the chart already, as the dashed grey line)
if all((r.setting == k).any() for k in LENGTHS):
    PARTNER = {(m, mem): classic_of(m) for m, mem, *_ in SERIES
               if classic_of(m) not in (None, TFT) and very_similar(at_lengths(m, mem), at_lengths(classic_of(m), 1))}
else:   # the longer games are not in yet: the one pair that passed in the 307-player field
    PARTNER = {("Claude Haiku 5.5", 1): "k34r"}
HIDDEN = ("Claude Sonnet 5.5", "GPT-6 Luna")
FLOOR = 240   # these two stay below this rank in every setting (the note under the chart says so)
OTHERS = {"Claude Sonnet 5.5 (effort xhigh)", "Gemini 2.5 Pro (2026 rerun)",
          "Llama 3.3 70B (2026 rerun)"}   # the other models without a line, named in the same note
PAPER = {"GPT-4o", "GPT-5", "Claude Sonnet 4", "Gemini 2.5 Pro", "Llama 3.3 70B"}   # Pal et al.'s, in the field, not drawn
missing = set(r[r.Name.str.startswith("LLM")].model) - {m for m, *_ in SERIES}
assert missing == OTHERS | set(HIDDEN) | PAPER, f"the 'not shown' note no longer matches the data: {sorted(missing)}"
if mode == "noise":
    keys = ["s63", "n1", "n5"]
    ticks = ["No noise", "1% noise", "5% noise"]
    planned = [20, 13, 7]
    xlabel = "Chance that any single move gets flipped by accident"
    title = "At 5% noise, only Astra, Opus 5.5 and Fable 5.2 still beat Tit for Tat"
    sub = (f"Mean rank out of {N} players in 63-turn games (20 no-noise, 13 at 1% and 7 at 5%).\n"
           "All three stay ahead with memory-2 and with memory-3, and none does with memory-1.")
    last = r[(r.setting == "n5") & r.Name.str.startswith("LLM")]
    ahead = last[last.mean_rank < s[("n5", TFT, 1)]].Name.tolist()   # the memory-1 strategies are "LLM: <model>"
    assert sorted(ahead) == sorted(f"LLM-m{k}: {m}" for m in HEROES for k in (2, 3)), f"title no longer true, ahead of Tit for Tat at 5% noise: {ahead}"
else:
    keys = ["s63", "s77", "s151", "s156", "s308"]
    ticks = ["63", "77", "151", "156", "308"]
    planned = [20] * 5
    xlabel = "Game length (turns per match)"
    title = "In longer games, Astra, Opus and Fable climb and the GPT-6.1 models slip"
    sub = f"Mean rank out of {N} players with no noise (20 tournaments at each of the five game lengths)."
    move = lambda m, mem=2: s[(keys[-1], m, mem)] - s[(keys[0], m, mem)]   # from the shortest games to the longest
    assert (max(move(m, mem) for m in HEROES for mem in (2, 3)) < 0   # every drawn line of the two climbs
            < min(move("GPT-6.1 Sol"), move("GPT-6.1 Terra"))), "title no longer true"
for m in HIDDEN:   # the note under the chart says so
    assert min(s[(k, m, mem)] for k in keys for mem in (1, 2, 3) if (k, m, mem) in s) > FLOOR, f"{m} is no longer below {FLOOR}th"
counts = [int(r[r.setting == k].tournaments.max()) for k in keys]
ticks = [t if c >= p else f"{t}\n({c} of {p} tournaments)" for t, c, p in zip(ticks, counts, planned)]

setup()
fig, ax = plt.subplots(figsize=(10.8, 6.5))
LEFT = 0.082
top = header(fig, LEFT, title, sub, [("m1", INK2, "memory-1"), ("m2", INK2, "memory-2"), ("m3", INK2, "memory-3"),
                                     ("twin", INK2, "Grudger (Haiku m1's classic twin)"),
                                     ("tft", GREY, "Tit for Tat")])
fig.subplots_adjust(left=LEFT, right=0.635, bottom=0.188, top=top)
xs = list(range(len(keys)))
ax.set_xlim(-0.28, xs[-1] + 0.13)
tft = [float(s[(k, TFT, 1)]) for k in keys]
tft_line(ax, xs, tft, zorder=2)
labels = [dict(y=tft[-1], name="Tit for Tat", value=rank_text(tft[-1]), kind="tft", color=GREY, ink=INK2)]
worst = max(tft)
for model, mem, lab, col, lw in SERIES:
    v = [float(s[(k, model, mem)]) for k in keys]
    hero = model in HEROES
    ax.plot(xs, v, color=col, lw=lw, zorder=6 if hero else 3, solid_capstyle="round")
    diamonds(ax, xs, v, col, memory=mem, s=64 if hero else 50, zorder=7 if hero else 4)
    labels.append(dict(y=v[-1], name=lab, value=rank_text(v[-1]), kind="llm" if mem == 1 else f"llm{mem}", color=col, lw=lw, bold=hero))
    worst = max(worst, max(v))
    if (model, mem) in PARTNER:   # over its chatbot's line and under its diamonds
        p = [float(s[(k, PARTNER[(model, mem)], 1)]) for k in keys]
        twin_line(ax, xs, p, col, zorder=3.5)
        labels.append(dict(y=p[-1], name=PARTNER_LABEL[PARTNER[(model, mem)]], value=rank_text(p[-1]), kind="twin",
                           color=col, ink=INK2))
        worst = max(worst, max(p))

lo = max(150, worst + 15)   # the axis ends a little below the lowest line
ax.set_ylim(lo, 1); ax.set_yticks([1] + list(range(50, int(lo) + 1, 50)))
ax.set_xticks(xs, ticks)
ax.set_xlabel(xlabel, fontsize=12, color=INK2, labelpad=8)
ax.set_ylabel(f"Mean rank out of {N} (1 = best)", fontsize=12, color=INK2)
bw(ax)
ax.tick_params(labelsize=11.5)
end_labels(ax, xs[-1], labels)
fig.text(LEFT, 0.02, "Omitted here are %s, our Gemini 2.5 Pro and Llama 3.3 70B, the drawn models' other memory versions,\n"
         "%s and %s, which stay below %dth, and the paper's five LLMs (still in the field)."
         % (label("Claude Sonnet 5.5 (effort xhigh)"), label(HIDDEN[0]), label(HIDDEN[1]), FLOOR),
         ha="left", va="bottom", fontsize=10, color=MUTED, linespacing=1.4)
fig.savefig(out, dpi=DPI)
print("ok", out, counts)
