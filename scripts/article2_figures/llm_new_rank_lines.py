"""The newer models' mean rank (out of the field size, 1 = best) across settings, in the same layout as
llm_rank_lines.py.
  noise:  63-turn games at 0, 1 and 5% noise (20, 13 and 7 tournaments)  -> new_llm_rank_noise.png
  length: no noise, games of 63, 77, 151, 156 and 308 turns (20 each)     -> new_llm_rank_by_length.png
One small panel per model (style.panel_lines): its memory-2 strategy (and memory-3 for Opus 5.5), the classic it plays
like, and Tit for Tat. GPT-6.1 Sol sits between Tit for Tat and GRIM, so its panel has those two. Opus 5.5 and
Claude Sonnet 4 play Forgiver, which has no player in the field. Claude Sonnet 5.5 and GPT-6 Luna mostly defect and rank
below 240th in every setting, so they are left off the 1-to-200 axis and named in a note (llm_new_rank.py shows them).
What the titles claim is checked against the data first.
Usage: python3 llm_new_rank_lines.py data/new_ranks.csv noise|length out.png [--dpi=200]"""
import sys
import pandas as pd
from style import setup, label, color_of, TFT, panel_lines, plays_like, panel_classic

r = pd.read_csv(sys.argv[1]); mode = sys.argv[2]; out = sys.argv[3]
DPI = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--dpi=")), 200))
N = int(r.players.max())
s = r.set_index(["setting", "model", "memory"]).mean_rank
HERO = "Claude Opus 5.5"
# (model as in the data, label, memories drawn)
SERIES = [(HERO, label(HERO), (2, 3)), ("GPT-6.1 Sol", label("GPT-6.1 Sol"), (2,)),
          ("GPT-6.1 Terra", label("GPT-6.1 Terra"), (2,)), ("Claude Haiku 5.5", label("Claude Haiku 5.5"), (2,)),
          ("GPT-5", "GPT-5 (Pal et al.)", (2,)), ("Claude Sonnet 4", "Claude Sonnet 4 (Pal et al.)", (2,))]
HIDDEN = ("Claude Sonnet 5.5", "GPT-6 Luna")
FLOOR = 240   # the hidden models stay below this rank in every setting (the note under the lines says so)
if mode == "noise":
    keys = ["s63", "n1", "n5"]
    ticks = ["No noise", "1% noise", "5% noise"]
    planned = [20, 13, 7]
    xlabel = "Chance that any single move gets flipped (63-turn games)"
    title = "At 5% noise, only Opus 5.5 with memory-2 or -3 still beats Tit for Tat"
    sub = f"Mean rank out of {N} (1 = best) in 63-turn games: 20 tournaments without noise, 13 at 1% and 7 at 5%.\n"
    last = r[(r.setting == "n5") & (r.Name != TFT)]
    ahead = last[last.mean_rank < s[("n5", TFT, 1)]].Name.tolist()
    assert sorted(ahead) == ["LLM-m2: " + HERO, "LLM-m3: " + HERO], f"title no longer true, ahead of Tit for Tat at 5% noise: {ahead}"
else:
    keys = ["s63", "s77", "s151", "s156", "s308"]
    ticks = ["63", "77", "151", "156", "308"]
    planned = [20] * 5
    xlabel = "Game length (turns per match), no noise"
    title = "In longer games, Opus 5.5 climbs and the GPT-6.1 models slip"
    sub = f"Mean rank out of {N} (1 = best) over 20 tournaments at each of the five game lengths, no noise.\n"
    move = lambda m: s[(keys[-1], m, 2)] - s[(keys[0], m, 2)]
    assert move(HERO) < 0 < min(move("GPT-6.1 Sol"), move("GPT-6.1 Terra")), "title no longer true"
sub += "Memory-2 strategies (hollow diamonds); for Opus 5.5 also memory-3 (with a dot)."
for m in HIDDEN:   # the note under the lines says so
    assert min(s[(k, m, mem)] for k in keys for mem in (1, 2, 3) if (k, m, mem) in s) > FLOOR, f"{m} is no longer below {FLOOR}th"

counts = [int(r[r.setting == k].tournaments.max()) for k in keys]
ticks = [t if c >= p else f"{t}\n({c} of {p} tournaments)" for t, c, p in zip(ticks, counts, planned)]
ranks = lambda m, mem: [float(s[(k, m, mem)]) for k in keys]
setup()
panels = []
for model, lab, mems in SERIES:
    c = panel_classic(model)
    panels.append(dict(name=lab, like=plays_like(model), color=color_of(model),
                       lines=[(ranks(model, mem), "hollow" if mem == 2 else "dot", 2.2 if mem == 2 else 1.4) for mem in mems],
                       classic=ranks(c, 1) if c else None, tft=ranks(TFT, 1)))
panel_lines(panels, ticks, N, xlabel, title, sub, out, DPI, m1_match=True,
            note="Not shown: %s and %s, which stay below %dth." % (label(HIDDEN[0]), label(HIDDEN[1]), FLOOR))
print("ok", out, counts)
