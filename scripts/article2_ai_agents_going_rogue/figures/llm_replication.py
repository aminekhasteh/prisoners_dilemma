"""Replicating Pal et al.: for Llama 3.3 70B and Gemini 2.5 Pro, the memory-one strategy the paper reports (Table S12)
next to the one we got with the paper's own wording (50 answers per question), in the layout of llm_strategies.py:
a number and a chance bar per column (first move, then after CC, CD, DC, DD). Each pair shares a background, and a
cell where the two differ is highlighted: Fisher's exact test on the two counts of cooperations out of 50 (both the
paper and our run asked each question 50 times), p < 0.05, unadjusted.

Usage: python3 llm_replication.py PAL_CSV OURS_CSV out.png [--dpi=200]
  PAL_CSV  = scripts/article2_llm_field/pal2026_memory1_treatments.csv (rows of table S12)
  OURS_CSV = scripts/article2_llm_field/new_llm_memory1_by_wording.csv (tags llama-3.3-70b_si, gemini-2.5-pro_si)"""
import sys
from pathlib import Path
import pandas as pd
from scipy.stats import fisher_exact
from matplotlib.patches import Rectangle, FancyBboxPatch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
import paths  # noqa: E402
paths.add_to_path(paths.SCRIPTS_SHARED_FIGURES)
from style import setup, plt, INK, INK2, MUTED, LINE, COOP, DEFECT, LLMS, diamond, move  # noqa: E402

pal = pd.read_csv(sys.argv[1]); ours = pd.read_csv(sys.argv[2]).set_index("tag"); out = sys.argv[3]
DPI = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--dpi=")), 200))
COLS = ("p0", "CC", "CD", "DC", "DD")
N_PAPER = 50                                   # the paper asked each question 50 times (as we did)
s12 = pal[pal.table == "S12"].set_index("model")
# (model, label, Pal model id, our tag, the paper's label, ours)
PAIRS = [("LLM: Llama 3.3 70B", "Llama 3.3 70B", "llama-3.3-70b", "llama-3.3-70b_si", "close to Generous Tit for Tat", "close to Forgiver"),
         ("LLM: Gemini 2.5 Pro", "Gemini 2.5 Pro", "gemini-2.5-pro", "gemini-2.5-pro_si", "close to Win-Stay Lose-Shift", "close to Forgiver")]
HI = "#fbe3a6"                                 # highlight behind a cell that differs (amber, light)
BAND = "#f4f3ef"

setup()
W, H = 112.0, 86.0
fig = plt.figure(figsize=(W / 10, H / 10))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.set_aspect("equal"); ax.axis("off")
PT = 10 / 72.0
XL, XR = 3.0, 109.0
XC = {"p0": 46.0, "CC": 63.0, "CD": 77.0, "DC": 91.0, "DD": 105.0}


def chance(cx, y, p, size=19):
    txt = "1" if p >= 0.995 else ("0" if p <= 0.005 else "%.2f" % p)
    ax.text(cx, y, txt, ha="center", va="center", fontsize=size, fontweight="bold", color=INK, zorder=4)
    w, h, yb = 10.4, 1.15, y - 3.6
    ax.add_patch(Rectangle((cx - w / 2, yb - h / 2), w, h, facecolor=DEFECT, edgecolor="none", zorder=3))
    if p > 0:
        ax.add_patch(Rectangle((cx - w / 2, yb - h / 2), w * p, h, facecolor=COOP, edgecolor="none", zorder=4))


def label(y, head, sub, x=XL, bold=True):
    ax.text(x, y + 1.4, head, ha="left", va="center", fontsize=13, fontweight="bold" if bold else "normal", color=INK)
    ax.text(x, y - 1.7, sub, ha="left", va="center", fontsize=11.5, color=MUTED)


ax.text(W / 2, H - 2.8, "Asking again with the paper's prompt gives different strategies", ha="center", va="top",
        fontsize=20, fontweight="bold", color=INK)
ax.text(W / 2, H - 7.5, "Pal et al.'s numbers next to mine, 50 answers per question each. Highlighted: the two differ "
        "(Fisher's exact test, p < 0.05).\nCircle = cooperate, square = defect. Filled = the chatbot, outline = the other player.",
        ha="center", va="top", fontsize=12, color=MUTED, linespacing=1.45)

Y0 = H - 21.5
label(Y0 - 0.9, "Last round", "chatbot, other player")
ax.text(XC["p0"], Y0 + 0.4, "Round 1", ha="center", va="center", fontsize=12.5, fontweight="bold", color=INK)
ax.text(XC["p0"], Y0 - 4.3, "first move", ha="center", va="center", fontsize=11.5, fontweight="bold", color=MUTED)
for o in ("CC", "CD", "DC", "DD"):
    move(ax, XC[o] - 3.0, Y0 + 0.4, o[0], 2.2, 1, PT); move(ax, XC[o] + 3.0, Y0 + 0.4, o[1], 2.2, 2, PT)
    ax.text(XC[o], Y0 - 4.3, o, ha="center", va="center", fontsize=11.5, fontweight="bold", color=MUTED)
ax.plot([XL, XR], [Y0 - 7.4, Y0 - 7.4], color=INK, lw=1.3, zorder=1)
xm = (XC["p0"] + XC["CC"]) / 2

y = Y0 - 14.0
diffs = []
for key, name, pid, tag, paper_lab, our_lab in PAIRS:
    a = {c: float(s12.loc[pid, c]) for c in COLS}
    b = {c: float(ours.loc[tag, c]) for c in COLS}
    n_ours = int(ours.loc[tag, "n"])
    top, bot = y + 5.2, y - 10.3 - 5.6
    ax.add_patch(FancyBboxPatch((XL - 1.0, bot), XR - XL + 2.0, top - bot, boxstyle="round,pad=0,rounding_size=1.6",
                                facecolor=BAND, edgecolor="none", zorder=0))
    for c in COLS:
        k1, k2 = round(a[c] * N_PAPER), round(b[c] * n_ours)
        p = fisher_exact([[k1, N_PAPER - k1], [k2, n_ours - k2]])[1]
        if p < 0.05:
            diffs.append((name, c, a[c], b[c], p))
            ax.add_patch(FancyBboxPatch((XC[c] - 6.0, y - 10.3 - 5.0), 12.0, 18.8, boxstyle="round,pad=0,rounding_size=1.2",
                                        facecolor=HI, edgecolor="none", zorder=1))
    diamond(ax, XL + 1.6, y + 0.5, 1.3, LLMS[key][2])
    label(y - 0.9, name + ", in the paper", paper_lab, x=XL + 4.5, bold=False)
    for c in COLS:
        chance(XC[c], y + 0.6, a[c])
    y -= 10.3
    diamond(ax, XL + 1.6, y + 0.5, 1.3, LLMS[key][2])
    label(y - 0.9, name + ", my run", our_lab, x=XL + 4.5)
    for c in COLS:
        chance(XC[c], y + 0.6, b[c])
    y -= 16.5
ax.plot([xm, xm], [y + 9.0, Y0 + 3.5], color=LINE, lw=1.0, zorder=1)
ax.text(W / 2, 3.6, "Bars show a chance: the blue share cooperates, the orange share defects.   "
        "Data: Pal et al. 2026, Table S12; my run uses the paper's wording.", ha="center", va="center", fontsize=11, color=MUTED)
fig.savefig(out, dpi=DPI)
print("ok", out)
for d in diffs:
    print("  differs: %s %s  paper %.2f  ours %.2f  p = %.2g" % d)
