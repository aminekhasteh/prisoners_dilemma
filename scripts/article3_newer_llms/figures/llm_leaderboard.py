"""A leaderboard of every LLM strategy we asked for in 2026, ranked by how it did across all the tournaments (Amin's doc
comments, 17 Dec 2026, 10:48 and 10:50 PM ET: "an llm eval leaderboard ... average of noise and no noise across different
length tournaments", with memory-1, memory-2 and memory-3 separate).

Score = the mean of three mean ranks out of the field: no noise (all 100 tournaments, five game lengths, each length
weighted equally as in prep_new.py), 1% noise (13 tournaments) and 5% noise (7). The three settings count equally, so
the 20 noisy tournaments are not drowned by the 100 without noise. Lower is better.
One row per strategy, best first: a bar in the model's colour that grows from last place towards first, the score at
its tip, the memory as the series' diamond next to the name (filled memory-1, hollow memory-2, hollow with a dot
memory-3) and in words. Tit for Tat is the dashed grey reference line. Pal et al.'s own strategies are players in the
field but are not listed (Amin, 17 Dec 2026). With the results folder, the note also gives the best score among all
players of the field and the top strategy's place among them.
The title is generic on purpose (Amin, 17 Dec 2026), so it makes no claim to check.
Usage: python3 llm_leaderboard.py data/new_ranks.csv out.png [--results=RESULTS_DIR] [--dpi=200]"""
import sys
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
import paths  # noqa: E402
paths.add_to_path(paths.SCRIPTS_SHARED_FIGURES)
from style import setup, plt, INK, INK2, MUTED, GREY, TFT, header, bw, color_of, label, tft_line  # noqa: E402

r = pd.read_csv(sys.argv[1]); out = sys.argv[2]
DPI = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--dpi=")), 200))
RES = next((Path(a.split("=", 1)[1]) for a in sys.argv if a.startswith("--results=")), None)
N = int(r.players.max())
KEYS = ["slen", "n1", "n5"]
PLANNED = {"slen": 100, "n1": 13, "n5": 7}     # the subtitle gives these counts
for k, n in PLANNED.items():
    assert int(r[r.setting == k].tournaments.max()) == n, f"subtitle no longer true: {k} has not {n} tournaments"
p = r[r.setting.isin(KEYS)].pivot_table(index=["Name", "model", "memory"], columns="setting", values="mean_rank")
p["score"] = p[KEYS].mean(axis=1)
p = p.reset_index()
ours = p[p.Name.str.startswith("LLM") & (p.model.isin(set(r[r.source.fillna("").str.contains("new")].model))
                                         | p.model.str.contains("2026 rerun"))]
PAL = {"GPT-5", "Claude Sonnet 4", "GPT-4o", "Gemini 2.5 Pro", "Llama 3.3 70B"}
assert not set(ours.model) & PAL, "a Pal et al. strategy got onto the leaderboard"
ours = ours.sort_values("score").reset_index(drop=True)
tft = float(p[p.Name == TFT].score.iloc[0])
top = ours.iloc[0]
TITLE = "LLM leaderboard across all tournaments"   # generic on purpose (Amin's doc comment, 17 Dec 2026)
note = "Pal et al.'s own strategies play in the field but are not listed here."
if "Claude Fable 5.2" in set(ours.model):   # its memory-3 run asked each question 25 times (its API balance)
    note += " Fable 5.2's memory-3 strategy comes from 25 answers per question, the others from 50."
if RES is not None:   # the whole field on the same score
    f = pd.concat([pd.read_csv(RES / ("%s_summary.csv" % s)).set_index("Name")["rank"]
                   for s in ("standard", "noise1", "noise5")], axis=1).mean(axis=1).sort_values()
    assert len(f) == N
    place = int((f < f[top.Name]).sum()) + 1
    nth = lambda n: "%d%s" % (n, "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th"))
    note += ("\nAmong all %d players the best score is %.1f (%s), and %s's memory-2 strategy places %s."
             % (N, f.iloc[0], f.index[0], top.model, nth(place)))

setup()
ROW = 0.3                                     # inches per row
W, LEFT, RIGHT, HEAD, BOTTOM = 10.8, 4.45, 0.3, 1.62, 1.22
H = HEAD + ROW * (len(ours) + 0.6) + BOTTOM
fig = plt.figure(figsize=(W, H))
topf = header(fig, 0.02, TITLE,
              f"Score = the average of three mean ranks out of {N} players: no noise (100 tournaments over five game lengths),\n"
              "1% noise (13 tournaments) and 5% noise (7), counted equally. Lower is better, so a longer bar is a better score.",
              [("m1", INK2, "memory-1"), ("m2", INK2, "memory-2"), ("m3", INK2, "memory-3"), ("tft", GREY, "Tit for Tat")])
ax = fig.add_axes([LEFT / W, BOTTOM / H, 1 - (LEFT + RIGHT) / W, topf - BOTTOM / H])
n = len(ours)
for i, row in ours.iterrows():
    y = i
    c = color_of(row.model)
    ax.barh(y, N - row.score, left=row.score, height=0.62, color=c, edgecolor="none", zorder=3)
    ax.text(row.score - 3, y, "%.1f" % row.score, ha="left", va="center", fontsize=10, color=INK,
            fontweight="bold" if i == 0 else "normal", zorder=5,
            bbox=dict(facecolor="white", edgecolor="none", pad=0.6))   # keeps a score readable over the Tit for Tat line
    tr = ax.get_yaxis_transform()
    ax.annotate("%d" % (i + 1), (0, y), xycoords=tr, xytext=(-LEFT * 72 + 14, 0), textcoords="offset points",
                ha="left", va="center", fontsize=10.5, color=MUTED, annotation_clip=False)
    ax.annotate(label(row.model), (0, y), xycoords=tr, xytext=(-LEFT * 72 + 56, 0), textcoords="offset points",
                ha="left", va="center", fontsize=10.5, color=INK, fontweight="bold" if i == 0 else "normal",
                annotation_clip=False)
    ax.annotate("memory-%d" % row.memory, (0, y), xycoords=tr, xytext=(-8, 0), textcoords="offset points",
                ha="right", va="center", fontsize=10, color=MUTED, annotation_clip=False)
    xd = -(LEFT - 38 / 72) / (W - LEFT - RIGHT)   # the memory's diamond, between the place and the name (axes fraction)
    if row.memory == 1:
        ax.scatter([xd], [y], transform=tr, s=44, marker="D", color=c, edgecolor="white", lw=1.3, clip_on=False, zorder=6)
    else:
        ax.scatter([xd], [y], transform=tr, s=38, marker="D", facecolor="white", edgecolor=c, lw=1.9, clip_on=False, zorder=6)
        if row.memory == 3:
            ax.scatter([xd], [y], transform=tr, s=6, color=c, lw=0, clip_on=False, zorder=6.1)
tft_line(ax, [tft, tft], [-0.7, n - 0.3], zorder=4)
ax.text(tft, -0.75, "Tit for Tat %.1f" % tft, ha="center", va="bottom", fontsize=9.5, color=INK2,
        bbox=dict(facecolor="white", edgecolor="none", pad=1.2), zorder=6)
ax.set_xlim(N, -22)   # room for the top score after its bar
ax.set_xticks([N, 250, 200, 150, 100, 50, 1])
ax.set_ylim(n - 0.4, -1.2)
ax.set_yticks(range(n), [""] * n)
bw(ax, y_grid=False)
ax.tick_params(axis="y", length=0); ax.tick_params(axis="x", labelsize=10.5)
ax.set_xlabel(f"Score: average mean rank out of {N} (1 = best)", fontsize=11.5, color=INK2, labelpad=6)
fig.text(0.02, 0.12 / H, note, fontsize=9.5, color=MUTED, va="bottom", linespacing=1.4)
fig.savefig(out, dpi=DPI)
print("ok", out, len(ours), "strategies;", note)
