"""Which LLMs did I ask? Total API cost of eliciting each new model's strategies, one horizontal bar per model,
split into its memory-1, memory-2 and memory-3 runs, sorted by total. Every label carries the model's effort setting.

Costs come from prep_elicitation_cost.py (every logged call's cost_usd in data/elicitation/raw/, the same runs as
section 1 of scripts/shared/elicitation/TRACKER.md, summed before rounding). Llama's total is marked with ≈ because its
early runs are scaled to what OpenRouter billed. Paper rows (Pal et al.) cost nothing and are left out.
Usage: python3 elicitation_cost.py data/.../elicitation_cost.csv out.png [--dpi=200]"""
import sys
from pathlib import Path
import pandas as pd
from matplotlib.patches import Patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
import paths  # noqa: E402
paths.add_to_path(paths.SCRIPTS_SHARED_FIGURES)
from style import label, setup, plt, INK, MUTED, bw  # noqa: E402

df = pd.read_csv(sys.argv[1]); out = sys.argv[2]
DPI = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--dpi=")), 200))
MEM = ["memory1", "memory2", "memory3"]
SHADES = ["#b9ddd6", "#5fae9f", "#1f6f62"]   # one teal (blue means cooperate elsewhere), light to dark = one to three rounds of memory
df["total"] = df[MEM].sum(axis=1)
df = df.sort_values("total").reset_index(drop=True)   # most expensive at the top

setup()
fig, ax = plt.subplots(figsize=(9, 5.4))
fig.subplots_adjust(left=0.30, right=0.95, top=0.85, bottom=0.24)
left = pd.Series(0.0, index=df.index)
for col, shade in zip(MEM, SHADES):
    ax.barh(df.index, df[col], left=left, height=0.62, color=shade, edgecolor="white", lw=0.6, zorder=3)
    left += df[col]
xmax = df["total"].max() * 1.16
for i, r in df.iterrows():
    ax.text(r.total + xmax * 0.012, i, ("≈" if r.approx else "") + "$%.2f" % r.total,
            va="center", ha="left", fontsize=10.5, color=INK, zorder=4)

ax.set_yticks(df.index, [label(m) for m in df.model], fontsize=10.5, color=INK)
ax.set_xlim(0, xmax)
ax.xaxis.set_major_formatter(lambda v, _: "$%g" % v)
ax.set_xlabel("API cost (US dollars)", fontsize=10.5, color=MUTED)
bw(ax, y_grid=False)

fig.text(0.03, 0.95, "Which LLMs did I ask?", fontsize=16, fontweight="bold", color=INK, va="bottom")
fig.text(0.03, 0.935, "What it cost to get each model's strategies, $%.2f for all eight" % df["total"].sum(),
         fontsize=11, color=MUTED, va="top")
ax.legend([Patch(color=s) for s in SHADES], ["memory-1", "memory-2", "memory-3"], loc="lower right",
          frameon=True, fontsize=10, title="Rounds of memory asked about", title_fontsize=9.5)
fig.text(0.03, 0.045, "Cost = tokens used x each provider's list price, logged per API run (repo: scripts/shared/elicitation/"
         "TRACKER.md).\n≈ Llama's memory-1 and memory-2 runs logged list price only, scaled to what OpenRouter billed.",
         fontsize=8.5, color=MUTED, va="bottom", linespacing=1.45)
fig.savefig(out, dpi=DPI)
print("wrote", out)
