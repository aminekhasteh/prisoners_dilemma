"""Mean rank of the five LLM strategies (out of the field size, 1 = best) across settings.
  noise:  63-turn games at 0, 1 and 5% noise (20, 13 and 7 tournaments)  -> llm_rank_noise.png
  length: no noise, games of 63, 77, 151, 156 and 308 turns (20 each)     -> llm_rank_by_length.png
Lengths are spaced evenly (they are the five fixed lengths of Axelrod's second tournament, not a scale).
If a setting has fewer tournaments than planned, the x label says so.
With --m2 it draws the memory-2 players ("LLM-m2: ...") with hollow diamonds.
One small panel per model (style.panel_lines): the model, the classic it plays like (style.PLAYS_LIKE) and Tit for Tat.
Claude Sonnet 4 plays Forgiver, which has no player in the field, so its panel has Tit for Tat only.
Usage: python3 llm_rank_lines.py data/ranks_by_setting.csv noise|length out.png [--m2] [--dpi=200]"""
import sys
import pandas as pd
from style import setup, LLMS, TFT, panel_lines, plays_like, panel_classic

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
    sub = (f"Mean rank out of {N} (1 = best) in 63-turn games: 20 tournaments without noise, 13 at 1% and 7 at 5%.")
else:
    r = r[r.condition == "standard"]
    keys = [("standard", t) for t in (63, 77, 151, 156, 308)]
    sel = lambda c, t: r[r.turns == t]
    ticks = ["63", "77", "151", "156", "308"]
    planned = [20] * 5
    xlabel = "Game length (turns per match), no noise"
    title = "In longer games, the forgivers climb and the grudge slides"
    sub = (f"Mean rank out of {N} (1 = best) over 20 tournaments at each of the five game lengths, no noise.")

if M2:
    title = {"noise": "With noise, the lead of the memory-2 strategies shrinks",
             "length": "With two rounds of memory, GPT-5 and Claude lead at every length"}[mode]
    sub += "\nHollow diamonds: memory-2 strategies."
counts = [int(sel(*k).tournaments.max()) for k in keys]
ticks = [t if c >= p else f"{t}\n({c} of {p} tournaments)" for t, c, p in zip(ticks, counts, planned)]
ranks = lambda name: [float(sel(*k).set_index("Name").loc[name, "mean_rank"]) for k in keys]
setup()
panels = []
for name, (short, _, col) in LLMS.items():
    c = panel_classic(name)
    v = ranks(name.replace("LLM: ", "LLM-m2: ") if M2 else name)
    panels.append(dict(name=short, like=plays_like(name), color=col, lines=[(v, "hollow" if M2 else "full", 2.2)],
                       classic=ranks(c) if c else None, tft=ranks(TFT)))
panel_lines(panels, ticks, N, xlabel, title, sub, out, DPI, m1_match=M2)
print("ok", out, counts)
