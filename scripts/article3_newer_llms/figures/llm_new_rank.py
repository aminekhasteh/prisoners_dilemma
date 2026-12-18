"""The newer models' rank among all players, next to Tit for Tat (dashed grey line). Pal et al.'s own five strategies
are still players in the field (so ranks stay out of all of them), but have no row since 17 Dec 2026 (Amin: they were
covered in the previous post and read as misleading here).
One row per model, grouped by maker; a bar joins its memory-1 rank (filled diamond), memory-2 rank (hollow diamond)
and memory-3 rank (hollow diamond with a dot), where the model has them; where a hollow diamond less than five
places away would hide the filled one, it is drawn small on top. Two numbers per row, above their diamonds:
the best and the worst rank of the model's versions (bold when that is a memory-2 or memory-3 strategy); numbers that
would collide are nudged apart. The dotted ring in a row's colour is the known strategy the model's memory-1 answers
play like (style.PLAYS_LIKE; none where no single strategy in the field matches, and none for GPT-6.3 Astra, whose
known strategy is Tit for Tat, the dashed line).
Colours: our own 2026 Gemini and Llama strategies keep the colours they have on the other charts, and the new models take the colour of their known strategy's family (style.PAIR_COLOR; dark grey where
there is none). One panel per setting found in data/new_ranks.csv, in this order: 63 turns; mean over the five
lengths; 1% noise; 5% noise. Three or four panels are laid out two by two, so the text stays readable at article width.
Usage: python3 llm_new_rank.py data/new_ranks.csv out.png [--dpi=200]"""
import sys
from pathlib import Path
import pandas as pd
from matplotlib.patheffects import withStroke

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
import paths  # noqa: E402
paths.add_to_path(paths.SCRIPTS_SHARED_FIGURES)
from style import (label, setup, plt, INK, INK2, MUTED, GREY, TFT, header, bw, classic_of, plays_like, color_of,  # noqa: E402
                   twin_ring, diamonds, rank_text, number_spots)

r = pd.read_csv(sys.argv[1]); out = sys.argv[2]
DPI = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--dpi=")), 200))
SETTINGS = [(k, t) for k, t in (("s63", "63 turns, no noise"), ("slen", "All lengths, no noise"),
                                ("n1", "63 turns, 1% noise"), ("n5", "63 turns, 5% noise"))
            if (r.setting == k).any()]
# (group, model as in the data, elicited by us in 2026?); every row is ours since Pal et al.'s were taken out
ROWS = [("ANTHROPIC", "Claude Opus 5.5", True), ("ANTHROPIC", "Claude Fable 5.2", True),
        ("ANTHROPIC", "Claude Sonnet 5.5", True), ("ANTHROPIC", "Claude Sonnet 5.5 (effort xhigh)", True),
        ("ANTHROPIC", "Claude Haiku 5.5", True),
        ("OPENAI", "GPT-6.1 Sol", True),
        ("OPENAI", "GPT-6.1 Terra", True), ("OPENAI", "GPT-6 Luna", True), ("OPENAI", "GPT-6.3 Astra", True),
        ("GOOGLE AND META", "Gemini 2.5 Pro (2026 rerun)", True), ("GOOGLE AND META", "Llama 3.3 70B (2026 rerun)", True)]
HALO = [withStroke(linewidth=2.8, foreground="white")]   # keeps a number readable where a line runs behind it
N = int(r.players.max())
TIE = 5      # ranks: closer than this, a hollow diamond covers the filled one, so a small one is drawn on top
APART = 30   # ranks: two numbers closer than this are nudged apart, so they never overlap

# y positions with a gap before each group
ys, groups, y = [], [], 0.0
for i, row in enumerate(ROWS):
    if i == 0 or row[0] != ROWS[i - 1][0]:
        groups.append((y, row[0])); y += 0.95
    ys.append(y); y += 1.0

setup()
n = len(SETTINGS)
nr = 1 if n <= 2 else 2; nc = -(-n // nr)
# the layout is set in inches, so the header and the row height stay the same whatever the number of panels
W, LEFT, RIGHT, WGAP, HGAP, BOTTOM = 10.4, 3.12, 0.28, 0.26, 0.62, 1.12
PH = 0.4 * (y + 1.05)                                    # one panel: the y axis runs from -1.45 to y - 0.4
fig = plt.figure(figsize=(W, 4))                         # the height is set once the header's is known
better = lambda m, k: all(r[(r.setting == st) & (r.model == m) & (r.memory == k)].mean_rank.iloc[0]
                         < r[(r.setting == st) & (r.model == m) & (r.memory == 1)].mean_rank.iloc[0] for st, _ in SETTINGS)
assert all(better(m, 2) for m in ("Claude Opus 5.5", "Claude Fable 5.2", "GPT-6.3 Astra", "GPT-6.1 Sol", "GPT-6.1 Terra")), \
    "title no longer true"
TITLE = ("More memory lifts Opus, Fable, Astra and both GPT-6.1s in every setting" if n > 1
         else "The newer LLMs, some climb, some fall to the bottom")
HEAD = 2.02                                              # title, two subtitle lines, the key and the panel titles
H = HEAD + nr * PH + (nr - 1) * HGAP + BOTTOM
fig.set_size_inches(W, H)
header(fig, 0.02, TITLE,
       f"All memory-1, -2 and -3 strategies in one {N}-player field (Knight et al.'s 272 plus {N - 272} LLM strategies).\n"
       "Numbers show each model's best and worst rank (bold for memory-2 or memory-3).",
       [("m1", INK2, "memory-1 (sees the last round)"), ("m2", INK2, "memory-2 (last two)"),
        ("m3", INK2, "memory-3 (last three)"), ("ring", INK2, "the known strategy it plays like")])
PW = (W - LEFT - RIGHT - (nc - 1) * WGAP) / nc
axes = fig.subplots(nr, nc, sharey=True, sharex=True, squeeze=False)
fig.subplots_adjust(left=LEFT / W, right=1 - RIGHT / W, bottom=BOTTOM / H, top=1 - HEAD / H,
                    wspace=WGAP / PW, hspace=HGAP / PH)
for ax in axes.ravel()[n:]: ax.set_visible(False)
for i, (ax, (key, head)) in enumerate(zip(axes.ravel(), SETTINGS)):
    s = r[r.setting == key].set_index(["model", "memory"]).mean_rank
    t = s.get((TFT, 1))
    ax.axvline(t, color=GREY, lw=1.3, ls=(0, (5, 3)), zorder=1)
    ax.text(t, -0.95, "Tit for Tat " + rank_text(t), ha="center", va="center", fontsize=9.5, color=INK2,
            bbox=dict(facecolor="white", edgecolor="none", pad=1.5), zorder=3)
    for yy, (_, m, _) in zip(ys, ROWS):
        col = color_of(m)
        v = {k: s.get((m, k)) for k in (1, 2, 3)}
        v = {k: x for k, x in v.items() if x is not None and x == x}
        if not v:
            continue
        c = classic_of(m)   # the known strategy this chatbot plays like, ringed in its colour, behind the diamonds
        if c and c != TFT and s.get((c, 1)) is not None:
            twin_ring(ax, s[(c, 1)], yy, col, s=200, lw=1.4, zorder=3)
        pts = list(v.values())
        if len(pts) > 1:
            ax.plot([min(pts), max(pts)], [yy, yy], color=col, alpha=0.45, lw=2.4, zorder=2, solid_capstyle="round")
        for k, x in v.items():
            diamonds(ax, [x], [yy], col, memory=k, s=70, zorder=4 + k)
        if 1 in v and any(abs(v[1] - v[k]) < TIE for k in (2, 3) if k in v):
            ax.scatter([v[1]], [yy], s=16, marker="D", color=col, lw=0, zorder=9)
        # the best and the worst of the model's versions, each above its diamond
        lo, hi = min(pts), max(pts)
        xl, xh = number_spots(lo, hi, APART, 3, N - 7) if len(pts) > 1 else (lo, hi)
        for val, x in ((lo, xl), (hi, xh)) if len(pts) > 1 else ((lo, xl),):
            mem = min(k for k, q in v.items() if q == val)
            ax.annotate(rank_text(val), (x, yy), xytext=(0, 8), textcoords="offset points", ha="center", va="bottom",
                        fontsize=9, color=INK if mem > 1 else INK2, fontweight="bold" if mem > 1 else "normal",
                        path_effects=HALO, zorder=10)
    ax.set_xlim(-16, N + 16); ax.set_xticks([1, 100, 200, N])
    ax.set_ylim(y - 0.4, -1.45); ax.set_yticks(ys, [""] * len(ys))
    ax.set_title(head, fontsize=12, color=INK, fontweight="bold", loc="left", pad=7)
    ax.set_title("%d tournaments" % r[r.setting == key].tournaments.max(), fontsize=10, color=MUTED, loc="right", pad=7)
    bw(ax)
    ax.tick_params(axis="y", length=0); ax.tick_params(axis="x", labelsize=11)
    if i + nc >= n: ax.tick_params(axis="x", labelbottom=True)      # no panel below this one
for ax in axes[:, 0]:                                               # first column: model names and group headers
    tr = ax.get_yaxis_transform()
    for yy, (_, m, new) in zip(ys, ROWS):   # bold: asked by us in 2026; under it, what its memory-1 answers play like
        name = label(m) if new else "%s  ·  Pal et al." % m
        ax.annotate(name, (0, yy), xycoords=tr, xytext=(-9, 1.5), textcoords="offset points", ha="right", va="bottom",
                    fontsize=10.5, color=INK if new else INK2, fontweight="bold" if new else "normal",
                    annotation_clip=False)
        ax.annotate(plays_like(m), (0, yy), xycoords=tr, xytext=(-9, -2.5), textcoords="offset points", ha="right",
                    va="top", fontsize=9.5, color=MUTED, annotation_clip=False)
    for gy, g in groups:
        ax.annotate(g, (0, gy), xycoords=tr, xytext=(-9, 0), textcoords="offset points", ha="right", va="center",
                    fontsize=10, fontweight="bold", color=MUTED, annotation_clip=False)
fig.text(0.02, 0.14 / H, "All asked by us in 2026, at each API's default effort unless marked xhigh. "
         "Pal et al.'s five are still in the field, not drawn.", fontsize=9.5, color=MUTED, va="bottom")
fig.supxlabel(f"Mean rank out of {N} (1 = best)", fontsize=12, color=INK2, y=(BOTTOM - 0.66) / H,
              x=(LEFT + (W - RIGHT)) / 2 / W)
fig.savefig(out, dpi=DPI)
print("ok", out, [k for k, _ in SETTINGS])
