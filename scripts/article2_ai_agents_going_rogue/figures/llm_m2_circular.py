"""The memory-2 strategies of Pal et al.'s five chatbots in every setting, as one circular bar chart (Amin, 2026-12-04:
"including everything as a barplot in a circular manner"). It shows what the two line charts llm_rank_by_length_m2.png
and llm_rank_noise_m2.png show, in one figure. The layout is Article 1's sse_circular.py, which follows Tanigawa et al.
2019 (Nat Commun 10:4064), Fig. 3b: bars around a ring, in groups, guide rings labelled in a gap, the key in the middle.

One group of bars per setting, clockwise from the top: no noise at 63, 77, 151, 156 and 308 turns (20 tournaments
each), then 63-turn games at 1% and 5% noise (13 and 7 tournaments). The bars stand in the same order in every group:
the five chatbots' memory-2 strategies, filled, in their colours, best first at 63 turns. A known strategy stands
right after its chatbot, as a dotted outline in the same colour, under the rule of the line charts: only where the two
are very similar (style.PLAYS_LIKE and style.very_similar), which leaves Grudger, for GPT-4o. Tit for Tat (k92r) is a
dashed grey arc across each group at its rank in that setting, so a bar that reaches past the arc ranked above it.
A bar runs from last place (the inner circle) towards first place (the outer circle): a longer bar is a better rank.
The number outside each bar is its mean rank. No ranges are drawn: for the players drawn, the best and the worst rank
in a setting are never more than RANGE places apart (the script prints the widest), which would hardly show at this scale.
What the title and the subtitle say is checked against the data before anything is drawn.
Usage: python3 llm_m2_circular.py data/part1/ranks_by_setting_m2.csv out.png [--dpi=200]"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
import paths  # noqa: E402
paths.add_to_path(paths.SCRIPTS_SHARED_FIGURES)
from style import setup, plt, INK, INK2, MUTED, LLMS, TFT, header, classic_of, very_similar, PARTNER_LABEL, rank_text  # noqa: E402

r = pd.read_csv(sys.argv[1]); out = sys.argv[2]
DPI = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--dpi=")), 200))
N = int(r.players.max())
rank = r.set_index(["condition", "turns", "Name"]).mean_rank
# (condition, turns, the group's name, the line under it, tournaments)
SETTINGS = [("standard", 63, "63 turns", "no noise", 20), ("standard", 77, "77 turns", "no noise", 20),
            ("standard", 151, "151 turns", "no noise", 20), ("standard", 156, "156 turns", "no noise", 20),
            ("standard", 308, "308 turns", "no noise", 20), ("noise1", 63, "1% noise", "63 turns", 13),
            ("noise5", 63, "5% noise", "63 turns", 7)]
LENGTHS = 5                                  # the first five groups: no noise, one per game length
value = lambda name, k: float(rank[(SETTINGS[k][0], SETTINGS[k][1], name)])
for c, t, name, _, planned in SETTINGS:      # the subtitle gives these counts
    found = int(r[(r.condition == c) & (r.turns == t)].tournaments.max())
    assert found == planned, f"subtitle no longer true: {found} tournaments at {name}, not {planned}"

m2 = lambda name: name.replace("LLM: ", "LLM-m2: ")
BARS = []                                    # (player in the data, label, colour, "chatbot" or "partner"), in drawing order
for n in sorted(LLMS, key=lambda n: value(m2(n), 0)):
    BARS.append((m2(n), LLMS[n][0], LLMS[n][2], "chatbot"))
    p = classic_of(n)
    if p and very_similar([value(m2(n), k) for k in range(LENGTHS)], [value(p, k) for k in range(LENGTHS)]):
        BARS.append((p, PARTNER_LABEL[p], LLMS[n][2], "partner"))
drawn = [b[0] for b in BARS] + [TFT]
# the title: GPT-5 and Claude are the two best of everything drawn at every length, and Tit for Tat beats both at 5% noise
LEAD = [m2("LLM: GPT-5"), m2("LLM: Claude Sonnet 4")]
for k in range(LENGTHS):
    assert set(sorted(drawn, key=lambda n: value(n, k))[:2]) == set(LEAD), f"title no longer true at {SETTINGS[k][2]}"
assert all(value(TFT, len(SETTINGS) - 1) < value(n, len(SETTINGS) - 1) for n in LEAD), "title no longer true at 5% noise"
RANGE = 15                                   # ranks: see the docstring
widest = int((r.max_rank - r.min_rank)[r.Name.isin(drawn)].max())
assert widest <= RANGE, f"a rank now moves {widest} places between tournaments: draw the ranges"

DOTTED, DASHED = (0, (1.0, 1.1)), (0, (4, 2.2))
TFT_INK = "#6f6e69"                          # a shade darker than Tit for Tat's grey on the line charts: the arc crosses bars
GAP, NOISE_GAP, TOP_GAP = 1.9, 3.0, 3.8      # empty slots: between groups, before the noise groups, at the top (the scale)
n_slots = len(SETTINGS) * len(BARS) + GAP * (len(SETTINGS) - 2) + NOISE_GAP + TOP_GAP
step = 2 * np.pi / n_slots
FULL = N - 1                                 # a bar's full length: first place
HOLE = 0.55 * FULL                           # the empty middle, where the key goes

setup()
# the layout, in inches, from the top: the header, the ring with its numbers and group names around it, the notes
FW, D, X0 = 10, 7.0, 0.3                     # the figure's width, the outer circle's diameter, the left edge of the text
HEAD, ABOVE, BELOW, FOOT = 1.39, 0.30, 0.82, 0.62
FH = HEAD + ABOVE + D + BELOW + FOOT
fig = plt.figure(figsize=(FW, FH))
top = header(fig, X0 / FW, "GPT-5 and Claude lead at every game length, but not at 5% noise",
             f"Mean rank of each LLM's memory-2 strategy, out of {N} players. A longer bar is a better rank.\n"
             "No noise has 20 tournaments at each game length; noise in 63-turn games has 13 tournaments at 1% and 7 at 5%.")
pairs = [(BARS[i - 1][1], label) for i, (_, label, _, kind) in enumerate(BARS) if kind == "partner"]
fig.text(X0 / FW, 0.14 / FH,
         "In every group the bars stand in the order of the key, clockwise. A bar that reaches past the dashed arc ranked\n"
         "above Tit for Tat in that setting."
         + "".join(f" {p} is the known strategy {c} plays like, in the same colour and dotted." for c, p in pairs),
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
for k, (_, _, name, under, _) in enumerate(SETTINGS):
    if k == LENGTHS: slot += NOISE_GAP - GAP
    start = slot
    for player, _, c, kind in BARS:
        th = (slot + 0.5) * step
        v = value(player, k)
        if kind == "chatbot":
            ax.bar(th, N - v, width=step * 0.8, bottom=0, color=c, edgecolor="white", lw=0.8, zorder=3)
        else:   # the known strategy: an outline only, dotted, in its chatbot's colour
            ax.bar(th, N - v, width=step * 0.62, bottom=0, facecolor="white", edgecolor=c, lw=1.6, linestyle=DOTTED, zorder=3)
        fig.text(*at(th, 0.18), rank_text(v), transform=inch, ha="center", va="center", fontsize=10.5,
                 color=INK if kind == "chatbot" else MUTED)
        slot += 1
    # Tit for Tat's rank in this setting: a dashed arc in a clear channel across the group, its number in the gap after it
    t = value(TFT, k)
    arc = np.linspace((start - 0.05) * step, (slot + 0.05) * step, 80)
    ax.plot(arc, np.full_like(arc, N - t), color="white", lw=3.4, solid_capstyle="butt", zorder=3.9)
    ax.plot(arc, np.full_like(arc, N - t), color=TFT_INK, lw=1.5, ls=DASHED, zorder=4)
    ax.text((slot + 0.62) * step, N - t, rank_text(t), ha="center", va="center", fontsize=10, color=TFT_INK, zorder=5,
            bbox=dict(fc="white", ec="none", pad=0.8))
    # the group's name outside the numbers, reading away from the ring
    mid = (start + slot) / 2 * step
    sx, sy = np.sin(mid), np.cos(mid)
    ha = "left" if sx > 0.3 else "right" if sx < -0.3 else "center"
    x, y = at(mid, 0.44 if ha != "center" else 0.38)
    y += 0.17 * (1 if sy > 0.45 else -1 if sy < -0.45 else 0)        # above the numbers at the top, below them at the bottom
    fig.text(x, y + 0.10, name, transform=inch, ha=ha, va="center", fontsize=12.5, color=INK, fontweight="bold")
    fig.text(x, y - 0.12, under, transform=inch, ha=ha, va="center", fontsize=10.5, color=MUTED)
    slot += GAP

# the key in the middle: the bars of a group in their order, then Tit for Tat
KEY = [(label, c, kind) for _, label, c, kind in BARS] + [("Tit for Tat", TFT_INK, "arc")]
ROW, MARK = 0.225, 0.31                      # a row's height, and the room its mark takes before the name (inches)
names = [fig.text(0, 0, label, transform=inch, ha="left", va="center_baseline", fontsize=10.5,
                  color=INK if kind == "chatbot" else INK2, fontweight="bold" if kind == "chatbot" else "normal")
         for label, _, kind in KEY]
x0 = cx - (MARK + max(t.get_window_extent(fig.canvas.get_renderer()).width for t in names) / fig.dpi) / 2
for i, ((_, c, kind), t) in enumerate(zip(KEY, names)):
    y = cy + ROW * ((len(KEY) - 1) / 2 - i)
    t.set_position((x0 + MARK, y))
    if kind == "chatbot":
        fig.add_artist(Rectangle((x0, y - 0.065), 0.2, 0.13, transform=inch, facecolor=c, edgecolor="none"))
    elif kind == "partner":
        fig.add_artist(Rectangle((x0 + 0.01, y - 0.06), 0.18, 0.12, transform=inch, facecolor="white", edgecolor=c, lw=1.5,
                                 linestyle=DOTTED))
    else:
        fig.add_artist(Line2D([x0 - 0.02, x0 + 0.22], [y, y], transform=inch, color=c, lw=1.5, ls=DASHED))
fig.savefig(out, dpi=DPI)
print("ok", out, [b[1] for b in BARS], "widest range", widest)
