"""The newer models' memory-1 strategies only: mean rank (out of the field size, 1 = best) across settings, in the
same layout as llm_new_rank_lines.py (Amin's doc comment, 17 Dec 2026: the noise chart "without the memory", for the
noise levels and for the game lengths).
  noise:  63-turn games at 0, 1 and 5% noise (20, 13 and 7 tournaments)  -> llm_m1_rank_noise.png
  length: no noise, games of 63, 77, 151, 156 and 308 turns (20 each)     -> llm_m1_rank_by_length.png
Lines: the memory-1 strategy (filled diamonds) of each newer model that plays mostly nice, in its own colour; the two
models each title is about are drawn bold. Claude Fable 5.2 answered exactly like Claude Opus 5.5 (Forgiver) and ranks
within 3 places of it everywhere, so its line is thinner and drawn on top. Tit for Tat (k92r) is the thin dashed grey line. A known strategy is drawn
as a row of small dots in its chatbot's colour only where the two rank alike at every game length
(style.very_similar), which leaves Grudger, for Claude Haiku 5.5.
Not drawn, and named in the note: Claude Sonnet 5.5 (high effort) and GPT-6 Luna, which mostly defect and stay below
240th; our 2026 reruns of Gemini 2.5 Pro and Llama 3.3 70B; Pal et al.'s five LLMs (still in the field). Titles and
the note are checked against the data.
Usage: python3 llm_m1_rank_lines.py data/new_ranks.csv noise|length out.png [--dpi=200]"""
import sys
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
import paths  # noqa: E402
paths.add_to_path(paths.SCRIPTS_SHARED_FIGURES)
from style import (label, label_short, setup, plt, INK2, MUTED, GREY, TFT, header, bw, classic_of, very_similar,  # noqa: E402
                   PARTNER_LABEL, color_of, twin_line, tft_line, diamonds, end_labels, rank_text)

r = pd.read_csv(sys.argv[1]); mode = sys.argv[2]; out = sys.argv[3]
DPI = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--dpi=")), 200))
N = int(r.players.max())
s = r.set_index(["setting", "model", "memory"]).mean_rank
ASTRA, OPUS, XHIGH, HAIKU = "GPT-6.3 Astra", "Claude Opus 5.5", "Claude Sonnet 5.5 (effort xhigh)", "Claude Haiku 5.5"
FABLE = "Claude Fable 5.2"   # answered exactly like Opus 5.5 (Forgiver): a thinner line drawn on top of Opus's
MODELS = [ASTRA, OPUS, FABLE, XHIGH, HAIKU, "GPT-6.1 Sol", "GPT-6.1 Terra"]
HIDDEN = ("Claude Sonnet 5.5", "GPT-6 Luna")
FLOOR = 240   # these two stay below this rank in every setting (the note says so)
RERUNS = {"Gemini 2.5 Pro (2026 rerun)", "Llama 3.3 70B (2026 rerun)"}
PAPER = {"GPT-4o", "GPT-5", "Claude Sonnet 4", "Gemini 2.5 Pro", "Llama 3.3 70B"}   # Pal et al.'s, in the field, not drawn
missing = set(r[r.Name.str.startswith("LLM")].model) - set(MODELS)
assert missing == RERUNS | set(HIDDEN) | PAPER, f"the 'not drawn' note no longer matches the data: {sorted(missing)}"
LENGTHS = ["s63", "s77", "s151", "s156", "s308"]
m1 = lambda k, m: float(s[(k, m, 1)])
PARTNER = {m: classic_of(m) for m in MODELS if classic_of(m) not in (None, TFT)
           and very_similar([m1(k, m) for k in LENGTHS], [m1(k, classic_of(m)) for k in LENGTHS])}
assert PARTNER == {HAIKU: "k34r"}, f"the key names Grudger for Haiku only: {PARTNER}"

if mode == "noise":
    keys = ["s63", "n1", "n5"]
    ticks = ["No noise", "1% noise", "5% noise"]
    planned = [20, 13, 7]
    xlabel = "Chance that any single move gets flipped by accident"
    HEROES = (XHIGH, HAIKU)
    title = "With memory-1, no newer model beats Tit for Tat once noise comes in"
    sub = (f"Mean rank out of {N} players in 63-turn games (20 no-noise, 13 at 1% and 7 at 5%), memory-1 strategies only.\n"
           "Sonnet 5.5 xhigh and Haiku 5.5 lead without noise and fall the furthest.")
    assert [m for m in MODELS if m1("s63", m) < m1("s63", TFT)] == [XHIGH, HAIKU], "no-noise leaders changed"
    assert all(m1(k, m) > m1(k, TFT) for k in ("n1", "n5") for m in MODELS), "title no longer true"
    fall = sorted(MODELS, key=lambda m: m1("s63", m) - m1("n5", m))[:2]
    assert set(fall) == set(HEROES), f"the two that fall furthest changed: {fall}"
else:
    keys = LENGTHS
    ticks = ["63", "77", "151", "156", "308"]
    planned = [20] * 5
    xlabel = "Game length (turns per match)"
    HEROES = (ASTRA, OPUS)
    title = "In longer games, memory-1 Astra and Opus 5.5 climb and Haiku 5.5 slips"
    sub = (f"Mean rank out of {N} players with no noise (20 tournaments at each of the five game lengths), memory-1 only.\n"
           "Sonnet 5.5 xhigh is the only newer model ahead of Tit for Tat at every length.")
    move = lambda m: m1(keys[-1], m) - m1(keys[0], m)   # from the shortest games to the longest
    assert max(move(m) for m in HEROES) < 0 < move(HAIKU), "title no longer true"
    assert [m for m in MODELS if all(m1(k, m) < m1(k, TFT) for k in keys)] == [XHIGH], "subtitle no longer true"
for m in HIDDEN:
    assert min(m1(k, m) for k in keys) > FLOOR, f"{m} is no longer below {FLOOR}th"
counts = [int(r[r.setting == k].tournaments.max()) for k in keys]
ticks = [t if c >= p else f"{t}\n({c} of {p} tournaments)" for t, c, p in zip(ticks, counts, planned)]

setup()
fig, ax = plt.subplots(figsize=(10.8, 6.5))
LEFT = 0.082
top = header(fig, LEFT, title, sub, [("m1", INK2, "memory-1"), ("twin", INK2, "Grudger (Haiku's classic twin)"),
                                     ("tft", GREY, "Tit for Tat")])
fig.subplots_adjust(left=LEFT, right=0.66, bottom=0.2, top=top)
xs = list(range(len(keys)))
ax.set_xlim(-0.28, xs[-1] + 0.13)
tft = [m1(k, TFT) for k in keys]
tft_line(ax, xs, tft, zorder=2)
labels = [dict(y=tft[-1], name="Tit for Tat", value=rank_text(tft[-1]), kind="tft", color=GREY, ink=INK2)]
worst = max(tft)
for model in MODELS:
    v = [m1(k, model) for k in keys]
    hero = model in HEROES
    col, lw = color_of(model), (3.2 if hero else 1.6 if model == FABLE else 2.0)
    z = 8 if model == FABLE else 6 if hero else 3
    ax.plot(xs, v, color=col, lw=lw, zorder=z, solid_capstyle="round")
    diamonds(ax, xs, v, col, memory=1, s=40 if model == FABLE else 64 if hero else 50, zorder=z + 1)
    labels.append(dict(y=v[-1], name=label_short(model), value=rank_text(v[-1]), kind="llm", color=col, lw=lw, bold=hero))
    worst = max(worst, max(v))
    if model in PARTNER:   # over its chatbot's line and under its diamonds
        p = [m1(k, PARTNER[model]) for k in keys]
        twin_line(ax, xs, p, col, zorder=3.5)
        labels.append(dict(y=p[-1], name=PARTNER_LABEL[PARTNER[model]], value=rank_text(p[-1]), kind="twin",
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
assert max(abs(m1(k, FABLE) - m1(k, OPUS)) for k in keys) < 3, "Fable 5.2 no longer ranks with Opus 5.5 (the note says so)"
fig.text(LEFT, 0.02, "Fable 5.2 answered exactly like Opus 5.5, so its thin purple line runs on top of Opus's.\n"
         "Not drawn are %s and %s, which mostly defect and stay below %dth,\n"
         "our reruns of Gemini 2.5 Pro and Llama 3.3 70B, and the paper's five LLMs (still in the field)."
         % (label(HIDDEN[0]), label(HIDDEN[1]), FLOOR),
         ha="left", va="bottom", fontsize=10, color=MUTED, linespacing=1.4)
fig.savefig(out, dpi=DPI)
print("ok", out, counts)
