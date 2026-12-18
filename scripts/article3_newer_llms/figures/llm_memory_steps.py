"""One, two or three rounds of memory in a 1x3 shared-panel layout by setting: no noise (mean over the five game
lengths; 63 turns alone while the longer games of a field are still running), 1% noise (63 turns), and 5% noise
(63 turns). Every model with all three strategies is drawn as a solid
line in its own colour with memory-depth diamonds (filled = memory-1, hollow = memory-2, hollow with a dot = memory-3).
Tit for Tat is dashed grey at each setting's rank, and paired classic references (Grudger (GRIM) in Haiku's brown,
Always Defect in Sonnet 5.5's maroon) are dotted in their model's colour at each setting's rank.
Usage: python3 llm_memory_steps.py data/new_ranks.csv out.png [--dpi=200]"""
import sys
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
import paths  # noqa: E402
paths.add_to_path(paths.SCRIPTS_SHARED_FIGURES)
from style import (label, setup, plt, INK, INK2, MUTED, GREY, TFT, header, bw, color_of,  # noqa: E402
                   twin_line, tft_line, diamonds, end_labels, rank_text)

r = pd.read_csv(sys.argv[1]); out = sys.argv[2]
DPI = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--dpi=")), 200))
N = int(r.players.max())
SET = [("slen", "No noise, all lengths") if (r.setting == "slen").any() else ("s63", "No noise, 63 turns"),
       ("n1", "1% noise, 63 turns"), ("n5", "5% noise, 63 turns")]
s = r.set_index(["setting", "model", "memory"]).mean_rank
models = [m for m, k in r.groupby("model").memory.nunique().items() if k == 3]
models.sort(key=lambda m: s[("n5", m, 3)])
HERO = {"Claude Opus 5.5", "GPT-6.3 Astra", "Claude Fable 5.2"}
PAIRED = [("k34r", "Grudger (GRIM)", color_of("Claude Haiku 5.5")),
          ("Defector", "Always Defect", color_of("Claude Sonnet 5.5"))]

setup()
W, H = 14.4, 6.8
fig = plt.figure(figsize=(W, H))
LEFT, RIGHT, WGAP, BOTTOM = 0.055, 0.725, 0.14, 0.145
top = header(fig, LEFT, "The second round of memory does most of the work",
             f"Every model with memory-1, -2 and -3 strategies, showing mean rank out of {N} across one, two and three rounds of memory.",
             [("m1", INK2, "memory-1"), ("m2", INK2, "memory-2"), ("m3", INK2, "memory-3"),
              ("twin", INK2, "paired known strategy in same colour"), ("tft", GREY, "Tit for Tat")],
             pad=0.74)   # room for the panel titles under the key
axes = fig.subplots(1, 3, sharey=True)
fig.subplots_adjust(left=LEFT, right=RIGHT, bottom=BOTTOM, top=top, wspace=WGAP)

labels = []
for idx, (ax, (key, head)) in enumerate(zip(axes, SET)):
    t = float(s[(key, TFT, 1)])
    tft_line(ax, [0.75, 3.25], [t, t], zorder=2)
    if idx == len(SET) - 1:
        labels.append(dict(y=t, name="Tit for Tat", value=rank_text(t), kind="tft", color=GREY, ink=INK2))
    for classic_id, classic_name, col in PAIRED:
        cv = float(s[(key, classic_id, 1)])
        twin_line(ax, [0.75, 3.25], [cv, cv], col, lw=2.1, zorder=2.5)
        if idx == len(SET) - 1:
            labels.append(dict(y=cv, name=classic_name, value=rank_text(cv), kind="twin", color=col, ink=INK2))
    for m in models:
        col = color_of(m)
        hero = m in HERO
        v = [float(s[(key, m, mem)]) for mem in (1, 2, 3)]
        ax.plot([1, 2, 3], v, color=col, lw=2.7 if hero else 1.85, zorder=6 if hero else 3.5, solid_capstyle="round")
        for mem in (1, 2, 3):
            diamonds(ax, [mem], [v[mem - 1]], col, memory=mem, s=62 if hero else 46, zorder=7 if hero else 4.5)
        if idx == 0 and m == "GPT-6.3 Astra":
            ax.text(2.08, v[1] - 4, rank_text(v[1]), ha="left", va="bottom", fontsize=9.2,
                    fontweight="bold", color=col, zorder=8)
        if idx == len(SET) - 1:
            labels.append(dict(y=v[-1], name=label(m), value=rank_text(v[-1]), kind="llm3",
                               color=col, lw=2.7 if hero else 1.85, bold=hero))
    ax.set_xlim(0.75, 3.25)
    ax.set_xticks([1, 2, 3])
    ax.set_ylim(N + 8, -4)
    ax.set_yticks([1, 50, 100, 150, 200, 250, N])
    ax.set_title(head, fontsize=11.0, fontweight="bold", color=INK, loc="left", pad=18)
    ax.text(0, 1.012, "%d tournaments" % r[r.setting == key].tournaments.max(), transform=ax.transAxes,
            fontsize=9.2, color=MUTED, ha="left", va="bottom")
    bw(ax)
    ax.tick_params(labelsize=10.5)

end_labels(axes[-1], 3.0, labels, fontsize=10.2, pad=0.16, key=0.28, line=1.45)
fig.supylabel(f"Mean rank out of {N} (1 = best)", fontsize=11.5, color=INK2, x=0.014, y=(BOTTOM + top) / 2)
fig.supxlabel("Rounds of memory the strategy looks at", fontsize=11.5, color=INK2, y=0.068, x=(LEFT + RIGHT) / 2)
NOTE = ("Memory-1 and -2 pool two prompt wordings while memory-3 used one, and Sonnet 5.5 (xhigh effort) used one wording "
        "for memory-1 and another for memory-2 and -3.")
if "Claude Fable 5.2" in models:   # its memory-3 run asked each question 25 times (its API balance)
    NOTE += "\nFable 5.2's memory-3 strategy comes from 25 answers per question, the others from 50."
fig.text(LEFT, 0.015, NOTE,
         fontsize=9.5, color=MUTED, va="bottom")
fig.savefig(out, dpi=DPI)
print("ok", out, models)
