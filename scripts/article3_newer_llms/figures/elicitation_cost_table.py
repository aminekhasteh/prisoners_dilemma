"""'Which LLMs did I ask?' as a table image for Substack: model, effort setting and total elicitation cost, one row
per model, most expensive first, with a total row and the source of the costs underneath. Same data and source as
elicitation_cost.py (prep_elicitation_cost.py, from the logged API calls).
Usage: python3 elicitation_cost_table.py data/.../elicitation_cost.csv out.png [--dpi=200]"""
import sys
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
import paths  # noqa: E402
paths.add_to_path(paths.SCRIPTS_SHARED_FIGURES)
from style import SHORTNAME, setup, plt, INK, MUTED, GRID, LINE  # noqa: E402

df = pd.read_csv(sys.argv[1]); out = sys.argv[2]
DPI = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--dpi=")), 200))
df["total"] = df[["memory1", "memory2", "memory3"]].sum(axis=1)
df = df.sort_values("total", ascending=False).reset_index(drop=True)

setup()
n = len(df)
fig = plt.figure(figsize=(8, 1.9 + 0.42 * (n + 2)))
ax = fig.add_axes([0.04, 0.17, 0.92, 0.70]); ax.set_xlim(0, 1); ax.set_ylim(n + 1.6, -0.9); ax.axis("off")
X = [0.02, 0.43, 0.98]   # model, effort (left aligned), cost (right aligned)
ROW_H = 1.0

def row(y, cells, bold=False, color=INK):
    w = "bold" if bold else "normal"
    ax.text(X[0], y, cells[0], ha="left", va="center", fontsize=11.5, fontweight=w, color=color)
    ax.text(X[1], y, cells[1], ha="left", va="center", fontsize=11.5, fontweight=w, color=color)
    ax.text(X[2], y, cells[2], ha="right", va="center", fontsize=11.5, fontweight=w, color=color)

row(-0.25, ["Model", "Effort setting", "Total cost"], bold=True)
ax.axhline(0.3, color=INK, lw=1.0)
for i, r in df.iterrows():
    y = i + 0.85
    if i % 2 == 0:
        ax.axhspan(y - 0.5, y + 0.5, color="#f4f4f2", lw=0, zorder=0)
    name = SHORTNAME.get(r.model, r.model)
    row(y, [name, r.effort, ("≈" if r.approx else "") + "$%.2f" % r.total])
ax.axhline(n + 0.35, color=INK, lw=1.0)
row(n + 0.95, ["All eight", "", "$%.2f" % df["total"].sum()], bold=True)
# thin border, as in theme_bw
fig.add_artist(plt.Rectangle((0.03, 0.15), 0.94, 0.735, transform=fig.transFigure, fill=False, ec="#333333", lw=0.8))

fig.text(0.03, 0.95, "Which LLMs did I ask?", fontsize=16, fontweight="bold", color=INK, va="bottom")
fig.text(0.03, 0.935, "Each model's total cost covers the memory-1, memory-2 and memory-3 questions",
         fontsize=11, color=MUTED, va="top")
fig.text(0.03, 0.115, "Cost = tokens used x each provider's list price, logged per API run (repo: scripts/shared/"
         "elicitation/TRACKER.md).\n≈ Llama's memory-1 and memory-2 runs logged list price only, scaled to what "
         "OpenRouter billed.", fontsize=8.5, color=MUTED, va="top", linespacing=1.45)
fig.savefig(out, dpi=DPI)
print("wrote", out)
