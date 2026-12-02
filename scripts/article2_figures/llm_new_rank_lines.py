"""The newer models' mean rank (out of the field size, 1 = best) across settings, one line per strategy, in the same layout as
llm_rank_lines.py.
  noise:  63-turn games at 0, 1 and 5% noise (20, 13 and 7 tournaments)  -> new_llm_rank_noise.png
  length: no noise, games of 63, 77, 151, 156 and 308 turns (20 each)     -> new_llm_rank_by_length.png
Lines: the memory-2 strategies of the four new models that mostly cooperate (hollow diamonds; Claude Opus 5.5 in bold
ink, GPT-6.1 Sol grey, Terra and Haiku in the ambers they share with Grudger), the memory-1 strategies of Opus 5.5 and Haiku 5.5
(thin, small filled diamonds), the two best strategies of Pal et al. in their own colours (GPT-5 and Claude Sonnet 4,
memory-2), and Tit for Tat (k92r) as a dashed grey reference.
Each classic is a dotted line in the colour(s) of the chatbots that play like it. Claude Sonnet 5.5 and GPT-6 Luna mostly defect and rank
below 240th in every setting, so they are left off the 1-to-200 axis and named in a note (llm_new_rank.py shows them).
What the titles claim is checked against the data first.
Usage: python3 llm_new_rank_lines.py data/new_ranks.csv noise|length out.png [--dpi=200]"""
import sys
import pandas as pd
from style import label, label_short, setup, plt, INK, INK2, MUTED, LINE, LLMS, TFT, axes_style, theme_bw, titles, classic_of, CLASSIC_PLAYER, color_of, dotted_line, swatch

r = pd.read_csv(sys.argv[1]); mode = sys.argv[2]; out = sys.argv[3]
DPI = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--dpi=")), 200))
N = int(r.players.max())
s = r.set_index(["setting", "model", "memory"]).mean_rank
HERO = "Claude Opus 5.5"
# (model as in the data, memory, label, style)
SERIES = [(HERO, 2, label_short(HERO) + ", m2", "hero"),
          (HERO, 3, label_short(HERO) + ", m3", "hero3"),
          ("GPT-6.1 Sol", 2, label_short("GPT-6.1 Sol"), "new"),
          ("GPT-6.1 Terra", 2, label_short("GPT-6.1 Terra"), "new"),
          ("Claude Haiku 5.5", 2, label_short("Claude Haiku 5.5"), "new"),
          (HERO, 1, label_short(HERO) + ", m1", "m1"),
          ("Claude Haiku 5.5", 1, label_short("Claude Haiku 5.5") + ", m1", "m1"),
          ("GPT-5", 2, "GPT-5 (Pal et al.)", "pal"),
          ("Claude Sonnet 4", 2, "Claude Sonnet 4 (Pal et al.)", "pal")]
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
sub += "Hollow diamonds: memory-2 (with a dot: memory-3). Small filled diamonds: memory-1. Dashed grey: Tit for Tat.\n"
sub += "Dotted, same colour: the classic each chatbot plays like (in brackets); Opus's and Claude Sonnet 4's Forgiver has no match."
# the classics the shown chatbots play like, each once (Sol plays between Tit for Tat and GRIM, both drawn)
PLAYER_LABEL = {p: lab.replace(" (GRIM)", "") for lab, p in CLASSIC_PLAYER.items()}
CLASSICS, WHO, PAIRS = [], {}, {}
for model, mem, lab, kind in SERIES:
    c = classic_of(model)
    if c and c != TFT:
        if c not in CLASSICS:
            CLASSICS.append(c)
        short = model.replace("Claude ", "").replace(" 5.5", "").replace("GPT-6.1 ", "")
        WHO.setdefault(c, [])
        if short not in WHO[c]:
            WHO[c].append(short); PAIRS.setdefault(c, []).append(color_of(model))
for m in HIDDEN:   # the note under the lines says so
    assert min(s[(k, m, mem)] for k in keys for mem in (1, 2, 3) if (k, m, mem) in s) > FLOOR, f"{m} is no longer below {FLOOR}th"

GREY, GREY1 = MUTED, "#8d8c87"
PAL = {short: col for short, _, col in LLMS.values()}
STYLE = {"hero": (dict(color=INK, lw=3.0, zorder=6), dict(s=90, facecolor="white", edgecolor=INK, lw=2.4, zorder=7)),
         "new": (dict(color=GREY, lw=2.0, zorder=4), dict(s=55, facecolor="white", edgecolor=GREY, lw=1.8, zorder=5)),
         "hero3": (dict(color=INK, lw=1.6, zorder=6), dict(s=70, facecolor="white", edgecolor=INK, lw=2.0, zorder=7)),
         "m1": (dict(color=GREY1, lw=1.2, zorder=3), dict(s=26, facecolor=GREY1, edgecolor=GREY1, lw=0.5, zorder=8))}
TEXT = {"hero": dict(fontsize=11.5, color=INK, fontweight="bold"), "hero3": dict(fontsize=11, color=INK, fontweight="bold"), "new": dict(fontsize=11, color=INK),
        "pal": dict(fontsize=11, color=INK2), "m1": dict(fontsize=10, color=MUTED), "tft": dict(fontsize=11, color=INK2)}

setup()
FIGW, LEFT, RIGHT = 11.6, 0.085, 0.655
fig, ax = plt.subplots(figsize=(FIGW, 6.6))
fig.subplots_adjust(left=LEFT, right=RIGHT, bottom=0.15, top=0.80)
xs = list(range(len(keys)))
counts = [int(r[r.setting == k].tournaments.max()) for k in keys]
ticks = [t if c >= p else f"{t}\n({c} of {p} tournaments)" for t, c, p in zip(ticks, counts, planned)]
tft = [float(s[(k, TFT, 1)]) for k in keys]
ax.plot(xs, tft, color=MUTED, lw=1.6, ls=(0, (4, 3)), zorder=2)
ends = [(tft[-1], "Tit for Tat", "tft", "dashed", [MUTED], 1.6)]
for c in CLASSICS:
    v = [float(s[(k, c, 1)]) for k in keys]
    dotted_line(ax, xs, v, PAIRS[c], zorder=5)
    ends.append((v[-1], "%s (%s)" % (PLAYER_LABEL[c], ", ".join(WHO[c])), "tft", "dotted", PAIRS[c], 0))
CLASSIC_TOP = max([0.0] + [float(s[(k, c, 1)]) for c in CLASSICS for k in keys])
top = 0.0
for model, mem, lab, kind in SERIES:
    v = [float(s[(k, model, mem)]) for k in keys]
    if kind == "pal":   # Pal et al.'s models keep their colour from the other charts
        line = dict(color=PAL[model], lw=1.8, zorder=4)
        mark = dict(s=50, facecolor="white", edgecolor=PAL[model], lw=1.8, zorder=5)
    else:
        line, mark = STYLE[kind]
        if kind in ("new", "m1") and classic_of(model):   # the colour it shares with its classic
            col = color_of(model)
            line = {**line, "color": col}; mark = {**mark, "edgecolor": col, **({"facecolor": col} if kind == "m1" else {})}
    ax.plot(xs, v, solid_capstyle="round", **line)
    ax.scatter(xs, v, marker="D", **mark)
    if kind == "hero3":
        ax.scatter(xs, v, s=10, color=INK, lw=0, zorder=8)
    ends.append((v[-1], lab, kind, "solid", [line["color"]], line["lw"])); top = max(top, max(v))
    if kind == "hero":   # where the highlighted line starts, so it can be read without the table
        ax.annotate("%d" % int(v[0] + 0.5), (xs[0], v[0]), xytext=(-13, 0), textcoords="offset points", ha="right",
                    va="center", fontsize=10.5, color=INK, fontweight="bold")


def rk(v):
    """Rank as a whole number, halves rounded up (100.5 -> 101), as in the article's tables."""
    return "%d" % int(v + 0.5)


GAP = 11   # rank units between label centres, so no two labels overlap


def spread(vals):
    """Label positions for values sorted top to bottom: as close to the values as they can be while staying GAP
    apart. A run of crowded labels ends up centred on its values, so no label sits further from its line than it
    has to (least squares, by pooling neighbours that would overlap)."""
    blocks = []   # [sum of (value - index * GAP), count] for each run of labels that moves together
    for i, y in enumerate(vals):
        blocks.append([y - i * GAP, 1])
        while len(blocks) > 1 and blocks[-2][0] / blocks[-2][1] > blocks[-1][0] / blocks[-1][1]:
            total, count = blocks.pop()
            blocks[-1][0] += total; blocks[-1][1] += count
    placed = []
    for total, count in blocks:
        first = len(placed)
        placed += [max(total / count, 6.0) + (first + j) * GAP for j in range(count)]   # 6: stay inside the axis
    return placed


ends.sort()
# the line samples start 0.3 inch right of the last point in both charts, whatever the number of columns
DX = 0.3 * (xs[-1] + 0.47) / (FIGW * (RIGHT - LEFT))   # 0.47 = the two x margins set below
X0 = xs[-1] + max(DX, 0.12 + DX / 3)   # clear of the panel border
X_SW = (X0, X0 + DX * 1.2); X_TXT = X0 + DX * 1.5   # line sample, then the label
for (y, lab, kind, sw, cols, lw), y_lab in zip(ends, spread([e[0] for e in ends])):
    ax.annotate(f"{lab}, {rk(y)}", (xs[-1], y), xytext=(X_TXT, y_lab), textcoords="data", ha="left",
                va="center", annotation_clip=False, **TEXT[kind])
    if abs(y_lab - y) > 2.5:
        ax.annotate("", (xs[-1], y), xytext=(X_SW[0], y_lab), annotation_clip=False,
                    arrowprops=dict(arrowstyle="-", color=LINE, lw=0.8, shrinkA=0, shrinkB=6))
    swatch(ax, *X_SW, y_lab, sw, cols, lw)

lo = max(200, max(top, CLASSIC_TOP) + 8)
ax.set_ylim(lo, 1); ax.set_yticks([1, 50, 100, 150, 200] + ([250] if lo > 250 else []))
ax.set_xlim(-0.35, xs[-1] + 0.12); ax.set_xticks(xs, ticks)
fig.text(LEFT, 0.012, "Not shown: %s and %s, which stay below %dth." % (label(HIDDEN[0]), label(HIDDEN[1]), FLOOR), ha="left",
         va="bottom", fontsize=10, color=MUTED)   # under the axis: the classics' lines can run along the bottom of the plot
ax.set_xlabel(xlabel, fontsize=12, color=INK2)
ax.set_ylabel(f"Mean rank out of {N} (1 = best)", fontsize=12, color=INK2)
theme_bw(ax, minor_x=False)   # ggplot2 theme_bw: Amin's rule for all plots
titles(fig, LEFT, 0.925, title, sub)
fig.savefig(out, dpi=DPI)
print("ok", out, counts)
