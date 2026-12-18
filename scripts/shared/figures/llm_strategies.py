"""The five LLM strategies of Pal et al. 2026 (Table S12) as five chances each: cooperating on the first move, and
cooperating after each outcome of the last round (CC, CD, DC, DD: the LLM's own move first). Same layout and marks as
Article 1's sse_math_p.py: a bar under each number, the blue share cooperates, the orange share defects.
The diamond next to each name is that model's colour in the rank charts.

With --new=data/new_llm_memory1.csv it draws the newer models instead (new_llm_strategies.png), grouped by maker.
Pal et al.'s own models are left out of this version since 17 Dec 2026 (Amin: they were covered in the previous
post and read as misleading next to the new ones). Every model has the diamond of its colour in the rank
charts. new_llm_memory1.csv is pooled over two prompt wordings, 50 calls each. --new takes several files separated by
commas, so models elicited later (late_llm_memory1.csv, same columns: GPT-6.3 Astra) join the others. The note under
this version is set justified between the table's edges (Amin's doc comment, 16 Dec 2026).

With --winners=data/winners.csv it adds a last group: the tournament winner of each setting (no noise, 1% and 5%
noise). They are not memory-one strategies, so their five numbers are measured from how they played, and the line
under each name says what it won (both come from prep_winners.py, which checks the wording against the results).

Usage: python3 llm_strategies.py data/llm_strategies.csv out.png [--new=data/new_llm_memory1.csv[,more.csv]]
       [--winners=data/winners.csv] [--dpi=200]"""
import sys
import pandas as pd
from style import label, color_of, justify, setup, plt, INK, MUTED, LINE, COOP, DEFECT, LLMS, diamond, move
from matplotlib.patches import Rectangle

d = pd.read_csv(sys.argv[1]).set_index("Name")
out = sys.argv[2]
DPI = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--dpi=")), 200))
NEW = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--new=")), None)
COLS = ("p0", "CC", "CD", "DC", "DD")
old = lambda n, sub=None: (LLMS[n][0], sub or LLMS[n][1], LLMS[n][2], {c: float(d.loc[n, c]) for c in COLS})
if NEW:
    nw = pd.concat([pd.read_csv(f) for f in NEW.split(",")]).set_index("model")
    CLASSIC = {"claude-opus-5-5": "Forgiver", "claude-sonnet-5-5": "close to Always Defect", "claude-haiku-5-5": "GRIM",
               "gpt-6.1-sol": "between Tit for Tat and GRIM", "gpt-6.1-terra": "close to GRIM",
               "gpt-6-luna": "close to Always Defect", "claude-sonnet-5-5-xhigh": "close to GRIM (50 calls)",
               "gpt-6.3-astra": "close to Tit for Tat",   # DC is 0.83 where Tit for Tat has 1
               "claude-fable-5-2": "Forgiver"}
    new = lambda m: (label(nw.loc[m, "label"]), CLASSIC[m], color_of(nw.loc[m, "label"]), {c: float(nw.loc[m, c]) for c in COLS})
    ROWS = [("group", "Anthropic"),
            new("claude-opus-5-5"), new("claude-sonnet-5-5"),
            # the same model pushed to think (effort xhigh: it thought in 80% of calls), one wording, 50 calls
            # (claude/project-thread-xnwceg 92fb974); at default effort it almost never thinks
            # DD is 0.08, so "close to GRIM": a bare name is kept for exact matches (Haiku 5.5 above)
            new("claude-sonnet-5-5-xhigh"),
            new("claude-haiku-5-5")]
    ROWS += [new(m) for m in ("claude-fable-5-2",) if m in nw.index]   # elicited after the others (late_llm_memory1.csv)
    ROWS += [("group", "OpenAI"),
            new("gpt-6.1-sol"), new("gpt-6.1-terra"), new("gpt-6-luna")]
    ROWS += [new(m) for m in ("gpt-6.3-astra",) if m in nw.index]   # elicited after the others (late_llm_memory1.csv)
    TITLE = "How the newer LLMs play with memory-1"   # generic, and names memory-1 (Amin's doc comments, 17 Dec 2026)
    SUB0 = "These are the memory-1 strategies, so each move depends only on the round before.\n"
    # short on purpose (Amin's doc comment, 17 Dec 2026): the rows already show each model's effort setting
    FOOT = ("Blue is the chance of cooperating, orange of defecting. Each newer model answered each question 100 times "
            "across two wordings (Sonnet\u00a05.5 xhigh 50 times in one).")
else:
    ROWS = [old(n) for n in ["LLM: Claude Sonnet 4", "LLM: Gemini 2.5 Pro", "LLM: GPT-4o", "LLM: GPT-5", "LLM: Llama 3.3 70B"]]
    TITLE = "Five LLMs, five strategies"
    SUB0 = ""
    FOOT = "Blue shows the chance of cooperating, and orange shows the chance of defecting.   Data from Pal et al. 2026, Table S12."
WIN = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--winners=")), None)
if WIN:
    SHORT = {"EvolvedLookerUp2_2_2": "Evolved Lookup table", "Evolved FSM 16 Noise 05": "Evolved FSM 16 (noise)",
             "DBS: 0.75, 3, 4, 3, 5": "DBS"}
    wn = pd.read_csv(WIN)
    wn = wn.fillna({"label2": ""})
    ROWS = ROWS + [("group", "Tournament winners")] + [
        (SHORT.get(w.Name, w.Name), (w.label + "\n" + w.label2).strip(), None, {c: float(getattr(w, c)) for c in COLS})
        for w in wn.itertuples()]
    FOOT = FOOT.replace("   Data from", "\nData from") + "\nWinners were measured from how they played in Knight et al.'s 63-turn tournaments, not asked."
NROW = sum(1 for r in ROWS if r[0] != "group"); NGRP = len(ROWS) - NROW
# the newer models' version is wider, so long names with their effort setting clear the first column (Amin's doc
# comment, 17 Dec 2026); the Part 1 version keeps its layout
WIDEN = 8.0 if NEW else 0.0
XL, XR = 3.0, 109.0 + WIDEN                  # the table's left and right edges
FOOT_PT, FOOT_LEAD = 11.5, 1.45              # the note's type size and line spacing
# the newer models' note is one justified paragraph between the table's edges; the Part 1 note stays centred
FOOT_LINES = justify(FOOT.replace("\n", " "), (XR - XL) / 10, FOOT_PT, DPI) if NEW else None
NFOOT = len(FOOT_LINES) - 1 if NEW else FOOT.count("\n")
TWO = 1.6                                    # extra room under a row whose description takes two lines
NTWO = sum(1 for r in ROWS if r[0] != "group" and "\n" in r[1])

setup()
W, H = 112.0 + WIDEN, 98.0 + 10.3 * (NROW - 5) + 4.5 * NGRP + 3.0 * NFOOT + TWO * NTWO   # data units; 1 unit = 0.1 inch
fig = plt.figure(figsize=(W / 10, H / 10))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.set_aspect("equal"); ax.axis("off")
PT = 10 / 72.0
XC = {k: x + WIDEN for k, x in {"p0": 44.0, "CC": 61.0, "CD": 75.0, "DC": 89.0, "DD": 103.0}.items()}


def chance(cx, y, p, size=19):
    txt = "1" if p >= 0.995 else ("0" if p <= 0.005 else "%.2f" % p)
    ax.text(cx, y, txt, ha="center", va="center", fontsize=size, fontweight="bold", color=INK)
    w, h, yb = 10.4, 1.15, y - 3.6
    ax.add_patch(Rectangle((cx - w / 2, yb - h / 2), w, h, facecolor=DEFECT, edgecolor="none", zorder=2))
    if p > 0:
        ax.add_patch(Rectangle((cx - w / 2, yb - h / 2), w * p, h, facecolor=COOP, edgecolor="none", zorder=3))


def label(y, head, sub, x=XL):
    ax.text(x, y + 1.4, head, ha="left", va="center", fontsize=13, fontweight="bold", color=INK)
    for i, line in enumerate(sub.split("\n")):   # a second line goes under the first
        ax.text(x, y - 1.7 - 2.3 * i, line, ha="left", va="center", fontsize=11.5, color=MUTED)


ax.text(W / 2, H - 2.8, TITLE, ha="center", va="top", fontsize=21, fontweight="bold", color=INK)
ax.text(W / 2, H - 7.5, SUB0 + "How likely each model is to cooperate on its first move, and after each thing that can happen in a round.\n"
        "Circle = cooperate, square = defect. Filled = the LLM, outline = the other player.",
        ha="center", va="top", fontsize=12.5, color=MUTED, linespacing=1.45)

# header
Y0 = H - 21.5
label(Y0 - 0.9, "Last round", "LLM, other player")
ax.text(XC["p0"], Y0 + 0.4, "Round 1", ha="center", va="center", fontsize=12.5, fontweight="bold", color=INK)
ax.text(XC["p0"], Y0 - 4.3, "first move", ha="center", va="center", fontsize=11.5, fontweight="bold", color=MUTED)
for o in ("CC", "CD", "DC", "DD"):
    move(ax, XC[o] - 3.0, Y0 + 0.4, o[0], 2.2, 1, PT); move(ax, XC[o] + 3.0, Y0 + 0.4, o[1], 2.2, 2, PT)
    ax.text(XC[o], Y0 - 4.3, o, ha="center", va="center", fontsize=11.5, fontweight="bold", color=MUTED)
ax.plot([XL, XR], [Y0 - 7.4, Y0 - 7.4], color=LINE, lw=1.0, zorder=1)
Y1 = Y0 - 11.9
label(Y1, "Chance the LLM", "cooperates next")
ax.text(XC["p0"], Y1, "p₀", ha="center", va="center", fontsize=14.5, fontweight="bold", color=INK)
for i, o in enumerate(("CC", "CD", "DC", "DD")):
    ax.text(XC[o], Y1, "p" + "₁₂₃₄"[i], ha="center", va="center", fontsize=14.5, fontweight="bold", color=INK)
ax.plot([XL, XR], [Y1 - 4.6, Y1 - 4.6], color=INK, lw=1.3, zorder=1)
xm = (XC["p0"] + XC["CC"]) / 2
ax.plot([xm, xm], [9.0 + 3.0 * NFOOT, Y0 + 3.5], color=LINE, lw=1.0, zorder=1)

y = Y1 - 10.6
for row in ROWS:
    if row[0] == "group":
        y += 2.0
        ax.text(XL, y, row[1].upper(), ha="left", va="center", fontsize=11, fontweight="bold", color=MUTED)
        ax.plot([XL + 4 + 1.25 * len(row[1]), xm - 2], [y, y], color=LINE, lw=1.0)
        y -= 6.5
        continue
    short, classic, col, vals = row
    if col:
        diamond(ax, XL + 1.3, y + 0.5, 1.3, col)
    label(y - 0.9, short, classic, x=XL + 4.0)
    for o in COLS:
        chance(XC[o], y + 0.6, vals[o])
    y -= 10.3 + (TWO if "\n" in classic else 0)

if FOOT_LINES:   # word by word on a shared baseline, the block centred where the centred note was
    step = FOOT_PT * FOOT_LEAD * PT
    for i, line in enumerate(FOOT_LINES):
        base = 4.0 + 1.6 * NFOOT + (NFOOT / 2 - i) * step - 0.26 * FOOT_PT * PT
        for word, x in line:
            ax.text(XL + 10 * x, base, word, ha="left", va="baseline", fontsize=FOOT_PT, color=MUTED)
else:
    ax.text(W / 2, 4.0 + 1.6 * NFOOT, FOOT,
            ha="center", va="center", fontsize=FOOT_PT, color=MUTED, linespacing=FOOT_LEAD)
fig.savefig(out, dpi=DPI)
print("ok", out)
