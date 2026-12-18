"""One, two or three rounds of memory for the newer models in every setting, as one circular bar chart (Amin's doc
comment, 17 Dec 2026: the 63-turn games with the other lengths, as the circular bar chart of the previous post). The
layout is Part 1's llm_m2_circular.py: bars around a ring in groups, guide rings labelled in the gap at the top, the
key in the middle, and Tit for Tat as a dashed grey arc across each group.

One group of bars per setting, clockwise from the top: 63-turn games without noise and at 1% and 5% noise (20, 13
and 7 tournaments), then games of 77 and 308 turns without noise (20 tournaments each). The bars stand in the same order in every group:
every model asked for memory-1, -2 and -3, best memory-2 rank first at 63 turns. A bar is the model's memory-2
strategy, filled in its colour, with the number at its tip. On each bar sit two diamonds in the series' code, in ink
so they read on the bar's colour: filled for its memory-1 strategy and hollow with a dot for its memory-3 strategy. A diamond past the bar's tip ranked better
than memory-2, one inside the bar ranked worse.
A bar runs from last place (the inner circle) towards first place (the outer circle): a longer bar is a better rank.
A known strategy is drawn after a model, as a dotted outline bar, only where it tracks the model's memory-2 strategy
(style.very_similar, the rule of the line charts); with this field none does, so the note does not mention one.
Three models are left out and named in the note: Claude Sonnet 5.5 at high effort, GPT-6 Luna and our 2026 Llama 3.3
70B, whose memory-2 and memory-3 strategies stay below FLOOR in every setting. Pal et al.'s own strategies are not
drawn (Amin, 17 Dec 2026), though they are players in the field.
What the title, the subtitle and the note say is checked against the data before anything is drawn.
Usage: python3 llm_memory_circular.py data/new_ranks.csv out.png [--dpi=200]"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
import paths  # noqa: E402
paths.add_to_path(paths.SCRIPTS_SHARED_FIGURES)
from style import (setup, plt, INK, INK2, MUTED, TFT, header, classic_of, very_similar, color_of, label_short,  # noqa: E402
                   label, diamonds, rank_text)

r = pd.read_csv(sys.argv[1]); out = sys.argv[2]
DPI = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--dpi=")), 200))
N = int(r.players.max())
rank = r.set_index(["setting", "model", "memory"]).mean_rank
# (setting, the group's name, the line under it, tournaments): the 63-turn games without and with noise, then the
# longer games without noise (Amin's doc comment, 17 Dec 10:45 PM ET: 151 and 156 turns left out). Noise was only run
# at 63 turns. A wider gap separates the two blocks.
SETTINGS = [("s63", "63 turns", "no noise", 20), ("n1", "63 turns", "1% noise", 13), ("n5", "63 turns", "5% noise", 7),
            ("s77", "77 turns", "no noise", 20), ("s308", "308 turns", "no noise", 20)]
BLOCK = 3                                    # the first three groups are the 63-turn games
LENGTH_KEYS = ["s63", "s77", "s151", "s156", "s308"]   # the known-strategy test uses all five lengths, as on the line charts
for key, name, _, planned in SETTINGS:       # the subtitle gives these counts
    found = int(r[r.setting == key].tournaments.max())
    assert found == planned, f"subtitle no longer true: {found} tournaments at {name}, not {planned}"
value = lambda model, mem, k: float(rank[(SETTINGS[k][0], model, mem)])

HIDDEN = ["Claude Sonnet 5.5", "GPT-6 Luna", "Llama 3.3 70B (2026 rerun)"]
FLOOR = 230                                  # the hidden models' memory-2 and -3 strategies rank below this everywhere
models = [m for m, k in r[r.Name.str.startswith("LLM")].groupby("model").memory.nunique().items() if k == 3]
for m in HIDDEN:
    assert m in models and min(value(m, mem, k) for mem in (2, 3) for k in range(len(SETTINGS))) > FLOOR, \
        f"the note no longer holds for {m}"
SHOWN = sorted((m for m in models if m not in HIDDEN), key=lambda m: value(m, 2, 0))
BARS = []                                    # (model or known strategy, label, colour, "model" or "partner")
for m in SHOWN:
    BARS.append((m, label_short(m), color_of(m), "model"))
    p = classic_of(m)
    if p and p != TFT and very_similar([float(rank[(k, m, 2)]) for k in LENGTH_KEYS], [float(rank[(k, p, 1)]) for k in LENGTH_KEYS]):
        BARS.append((p, p, color_of(m), "partner"))
assert not any(kind == "partner" for *_, kind in BARS), "a known strategy is drawn now: name it in the note"
# the title: memory-2 beats memory-1 everywhere for all shown models but one, and memory-3 is better than memory-2
# everywhere for one model and worse everywhere for another
every = lambda m, better, worse: all(value(m, better, k) < value(m, worse, k) for k in range(len(SETTINGS)))
lifted = [m for m in SHOWN if every(m, 2, 1)]
assert len(lifted) == len(SHOWN) - 1 == 5, f"title no longer true: memory-2 beats memory-1 everywhere for {lifted}"
assert any(every(m, 3, 2) for m in SHOWN) and any(every(m, 2, 3) for m in SHOWN), "title no longer true (memory-3)"
TITLE = "A second round of memory lifts five of six models, a third is hit or miss"

DOTTED, DASHED = (0, (1.0, 1.1)), (0, (4, 2.2))
TFT_INK = "#6f6e69"                          # a shade darker than Tit for Tat's grey on the line charts: the arc crosses bars
GAP, NOISE_GAP, TOP_GAP = 1.9, 3.0, 3.8      # empty slots: between groups, before the noise groups, at the top (the scale)
n_slots = len(SETTINGS) * len(BARS) + GAP * (len(SETTINGS) - 2) + NOISE_GAP + TOP_GAP
step = 2 * np.pi / n_slots
FULL = N - 1                                 # a bar's full length: first place
HOLE = 0.8 * FULL                            # the empty middle, where the key goes

setup()
FW, D, X0 = 10, 7.0, 0.3                     # the figure's width, the outer circle's diameter, the left edge of the text
HEAD, ABOVE, BELOW, FOOT = 1.39, 0.30, 0.82, 0.62
FH = HEAD + ABOVE + D + BELOW + FOOT
fig = plt.figure(figsize=(FW, FH))
top = header(fig, X0 / FW, TITLE,
             f"Mean rank out of {N} players. Bars are memory-2, diamonds memory-1 and memory-3. A longer bar is a better rank.\n"
             "No noise has 20 tournaments at each game length; noise in 63-turn games has 13 tournaments at 1% and 7 at 5%.")
fig.text(X0 / FW, 0.14 / FH,
         "A diamond past a bar's tip ranked better than memory-2. A bar or diamond past the dashed arc ranked above Tit for Tat.\n"
         "Not drawn: Sonnet 5.5 (high effort), GPT-6 Luna and our Llama 3.3 70B, whose memory-2 and -3 strategies rank below %dth."
         % FLOOR,
         ha="left", va="bottom", fontsize=10, color=MUTED, linespacing=1.4)
R = D / 2
cx, cy = FW / 2, top * FH - ABOVE - R        # the ring's centre
ax = fig.add_axes([(cx - R) / FW, (cy - R) / FH, D / FW, D / FH], projection="polar")
ax.set_theta_zero_location("N"); ax.set_theta_direction(-1)
ax.set_ylim(-HOLE, FULL); ax.axis("off")
inch = fig.dpi_scale_trans
at = lambda theta, d: (cx + (R + d) * np.sin(theta), cy + (R + d) * np.cos(theta))   # d inches outside the outer circle
ring = np.linspace(0, 2 * np.pi, 600)
nth = lambda n: "%d%s" % (n, "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th"))
for q in (1, 50, 100, 150, 200, 250):        # guide rings, labelled in the gap at the top
    if q > 1: ax.plot(ring, np.full_like(ring, N - q), color="#ebebeb", lw=1.0, zorder=0)
    ax.text(0, N - q, nth(q), ha="center", va="center", fontsize=10, color="#4d4d4d", zorder=5,
            bbox=dict(fc="white", ec="none", pad=1.4))
ax.plot(ring, np.full_like(ring, FULL), color="#333333", lw=0.9, solid_capstyle="butt", zorder=2)   # first place
ax.plot(ring, np.zeros_like(ring), color="#333333", lw=0.9, solid_capstyle="butt", zorder=3.5)      # last place: the bars' baseline
fig.text(*at(0, 0.17), "rank", transform=inch, ha="center", va="center", fontsize=10, color=MUTED, fontweight="bold")

slot = TOP_GAP / 2
for k, (_, name, under, _) in enumerate(SETTINGS):
    if k == BLOCK: slot += NOISE_GAP - GAP
    start = slot
    for model, _, c, kind in BARS:
        th = (slot + 0.5) * step
        v = value(model, 2, k)
        ax.bar(th, N - v, width=step * 0.8, bottom=0, color=c, edgecolor="white", lw=0.8, zorder=3)
        for mem in (1, 3):                   # the other two memories as diamonds on the bar
            diamonds(ax, [th], [N - value(model, mem, k)], INK, memory=mem, s=46, zorder=6 + mem / 10)
        fig.text(*at(th, 0.18), rank_text(v), transform=inch, ha="center", va="center", fontsize=10.5, color=INK)
        slot += 1
    # Tit for Tat's rank in this setting: a dashed arc in a clear channel across the group, its number in the gap after it
    t = float(rank[(SETTINGS[k][0], TFT, 1)])
    arc = np.linspace((start - 0.05) * step, (slot + 0.05) * step, 80)
    ax.plot(arc, np.full_like(arc, N - t), color="white", lw=3.4, solid_capstyle="butt", zorder=3.9)
    ax.plot(arc, np.full_like(arc, N - t), color=TFT_INK, lw=1.5, ls=DASHED, zorder=4)
    ax.text((slot + 0.62) * step, N - t, rank_text(t), ha="center", va="center", fontsize=10, color=TFT_INK, zorder=5,
            bbox=dict(fc="white", ec="none", pad=0.8))
    mid = (start + slot) / 2 * step          # the group's name outside the numbers, reading away from the ring
    sx, sy = np.sin(mid), np.cos(mid)
    ha = "left" if sx > 0.3 else "right" if sx < -0.3 else "center"
    x, y = at(mid, 0.44 if ha != "center" else 0.38)
    y += 0.17 * (1 if sy > 0.45 else -1 if sy < -0.45 else 0)
    fig.text(x, y + 0.10, name, transform=inch, ha=ha, va="center", fontsize=12.5, color=INK, fontweight="bold")
    fig.text(x, y - 0.12, under, transform=inch, ha=ha, va="center", fontsize=10.5, color=MUTED)
    slot += GAP

# the key in the middle: the bars of a group in their order, the two diamonds, then Tit for Tat
KEY = ([(lab, c, "model") for _, lab, c, _ in BARS]
       + [("memory-1", INK, "m1"), ("Tit for Tat", TFT_INK, "arc")])   # memory-3 shares the memory-1 row
ROW, MARK = 0.205, 0.31                      # a row's height, and the room its mark takes before the name (inches)
names = [fig.text(0, 0, lab, transform=inch, ha="left", va="center_baseline", fontsize=10.5,
                  color=INK if kind == "model" else INK2, fontweight="bold" if kind == "model" else "normal")
         for lab, _, kind in KEY]
x0 = cx - (MARK + max(t.get_window_extent(fig.canvas.get_renderer()).width for t in names) / fig.dpi) / 2
for i, ((_, c, kind), t) in enumerate(zip(KEY, names)):
    y = cy + ROW * ((len(KEY) - 1) / 2 - i) - (0.08 if i >= len(BARS) else 0)   # a little air before the marks
    t.set_position((x0 + MARK, y))
    if kind == "model":
        fig.add_artist(Rectangle((x0, y - 0.065), 0.2, 0.13, transform=inch, facecolor=c, edgecolor="none"))
    elif kind == "m1":
        kx, ky = fig.transFigure.inverted().transform(inch.transform((x0 + 0.1, y)))
        key_ax = fig.add_axes([kx - 0.01, ky - 0.01, 0.02, 0.02]); key_ax.axis("off")
        key_ax.set_xlim(-1, 1); key_ax.set_ylim(-1, 1)
        diamonds(key_ax, [0], [0], c, memory=1, s=46)
        t.set_text("memory-1")                 # then, on the same row, the memory-3 diamond and its name
        w = t.get_window_extent(fig.canvas.get_renderer()).width / fig.dpi
        kx, ky = fig.transFigure.inverted().transform(inch.transform((x0 + MARK + w + 0.28, y)))
        key_ax = fig.add_axes([kx - 0.01, ky - 0.01, 0.02, 0.02]); key_ax.axis("off")
        key_ax.set_xlim(-1, 1); key_ax.set_ylim(-1, 1)
        diamonds(key_ax, [0], [0], c, memory=3, s=46)
        fig.text(x0 + MARK + w + 0.47, y, "memory-3", transform=inch, ha="left", va="center_baseline", fontsize=10.5, color=INK2)
    else:
        fig.add_artist(Line2D([x0 - 0.02, x0 + 0.22], [y, y], transform=inch, color=c, lw=1.5, ls=DASHED))
fig.savefig(out, dpi=DPI)
print("ok", out, [b[1] for b in BARS])
